"""Run everything you have written on one corpus, and print the numbers. (Given.)

    python3 bench.py           # 2,000 vectors of 32 numbers
    python3 bench.py --quick   # 600 vectors, for a fast look

Each index is tuned to the same recall on one set of queries and measured on another.
Work is calls to the score function per query; ms is the median wall-clock time of one
query in this Python; bytes are per vector, as float32 and int32 would store them.
NumPy, if installed, adds one line: brute force as a single matrix product (BLAS).
"""

import json
import pathlib
import sys
import time

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
LESSONS = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))

QUICK = "--quick" in sys.argv
N, DIM, GROUPS = (600, 32, 24) if QUICK else (2000, 32, 60)
K, TARGET = 10, 0.95


def not_yet(exc):
    """Name the first stage whose function is still a stub."""
    import importlib
    import inspect
    for lesson in LESSONS:
        func = getattr(importlib.import_module(lesson["file"][:-3]), lesson["target"])
        if "raise NotImplementedError(" in inspect.getsource(func):
            print(f"\n  Not yet: stage {lesson['id']}, {lesson['target']} in {lesson['file']}. "
                  f"python3 check.py {lesson['id']}\n")
            return
    raise exc


def row(name, recall, work, ms, nbytes, build="", note=""):
    print(f"  {name:<22} {recall:>6.3f} {work:>8.0f} {ms:>8.2f} {nbytes:>7.1f} {build:>8} {note}")


def main():
    import world
    from exact import dot, exact_gold, mean_recall, scan
    from measure import FLOAT_BYTES, median_latency, timed, work_per_query

    clock = time.perf_counter
    vectors = world.corpus(N, DIM, GROUPS, seed=7)      # unit vectors already
    both = world.queries(80, DIM, GROUPS, seed=7)
    tune_q, held_q = both[:40], both[40:]
    counted = world.Counted(dot)
    tune = (tune_q, exact_gold(vectors, tune_q, K, dot))
    held = (held_q, exact_gold(vectors, held_q, K, dot))
    print(f"\n  {N} vectors, {DIM} numbers each, {GROUPS} clusters; k = {K}; tuned to recall {TARGET} "
          f"on {len(tune_q)} queries, measured on {len(held_q)} others\n")
    print(f"  {'index':<22} {'recall':>6} {'work':>8} {'ms':>8} {'bytes':>7} {'build s':>8}")

    rows = []

    def measure(name, search, nbytes, build="", note=""):
        recall = mean_recall(search, *held, K)
        work = work_per_query(lambda q, k: search(q, k), held_q, K, counted)
        ms = 1e3 * median_latency(search, held_q, K, clock)
        row(name, recall, work, ms, nbytes, build, note)
        rows.append({"name": name, "recall": recall, "work": work, "ms": ms, "bytes": nbytes})

    flat = lambda q, k: scan(q, vectors, k, counted)
    measure("exact (Python scan)", flat, DIM * FLOAT_BYTES)
    try:
        import numpy as np
        keys, matrix = list(vectors), np.array(list(vectors.values()), dtype=np.float32)

        def blas(q, k):
            scores = matrix @ np.asarray(q, dtype=np.float32)
            top = np.argsort(-scores, kind="stable")[:k]
            return [(keys[i], float(scores[i])) for i in top]
        ms = 1e3 * median_latency(blas, held_q, K, clock)
        row("exact (NumPy, BLAS)", mean_recall(blas, *held, K), N, ms, DIM * FLOAT_BYTES,
            note="same work, one C call")
        rows.append({"name": "exact (NumPy, BLAS)", "recall": 1.0, "work": N, "ms": ms, "bytes": DIM * FLOAT_BYTES})
    except ImportError:
        print("  exact (NumPy, BLAS)    (NumPy is not installed)")

    from ivf import build_ivf, ivf_bytes, ivf_search
    from tune import frontier, tune_and_report
    ivf, secs = timed(lambda: build_ivf(vectors, 32, seed=0), clock)
    make = lambda p: (lambda q, k: ivf_search(ivf, vectors, q, k, p, counted))
    chosen = tune_and_report(make, [1, 2, 3, 4, 6, 8, 12, 16, 32], tune, held, K, TARGET, counted)
    measure(f"ivf nprobe={chosen['setting']}", make(chosen["setting"]), ivf_bytes(ivf, DIM), f"{secs:.2f}",
            f"tune recall {chosen['tune_recall']:.3f}")

    from hnsw import build_hnsw, delete, hnsw_bytes, hnsw_search, search_alive
    graph, secs = timed(lambda: build_hnsw(vectors, 8, 0, dot, 40), clock)
    make = lambda ef: (lambda q, k: hnsw_search(graph, q, k, ef, counted))
    chosen = tune_and_report(make, [10, 16, 24, 32, 48, 64, 96, 128], tune, held, K, TARGET, counted)
    ef = chosen["setting"]
    measure(f"hnsw M=8 ef={ef}", make(ef), hnsw_bytes(graph, DIM), f"{secs:.2f}",
            f"tune recall {chosen['tune_recall']:.3f}")

    print("\n  The frontier of each dial, on the held-out queries (recall, work):")
    for name, make, settings in (
            ("ivf nprobe", lambda p: (lambda q, k: ivf_search(ivf, vectors, q, k, p, counted)), [1, 2, 4, 8, 16]),
            ("hnsw ef", lambda e: (lambda q, k: hnsw_search(graph, q, k, e, counted)), [10, 20, 40, 80, 160])):
        cells = [f"{r['setting']}: {r['recall']:.2f} / {r['work']:.0f}" for r in frontier(make, settings, *held, K, counted)]
        print(f"  {name:<11} " + "   ".join(cells))

    print()
    from quant import int8_bytes, int8_index, int8_search
    index, secs = timed(lambda: int8_index(vectors), clock)
    measure("int8 scan (asymmetric)", lambda q, k: int8_search(index, q, k, counted), int8_bytes(DIM), f"{secs:.2f}")

    print("\n  Deleting 20% of the vectors with tombstones (hnsw, same ef):")
    for key in list(vectors)[::5]:
        delete(graph, key)
    live = {k: v for k, v in vectors.items() if k not in graph["deleted"]}
    gold = exact_gold(live, held_q, K, dot)
    alive = lambda q, k: search_alive(graph, q, k, ef, counted)
    print(f"  recall {mean_recall(alive, held_q, gold, K):.3f} against the exact answer of the live vectors, "
          f"work {work_per_query(alive, held_q, K, counted):.0f} per query (the pool grew by "
          f"{len(graph['deleted'])})")

    from filters import matches, overfetch_search, post_filter_search, pre_filter_search
    meta = world.metadata(list(vectors), seed=7)
    where = {"source": "patent"}
    share = sum(matches(m, where) for m in meta.values()) / len(meta)
    graph = build_hnsw(vectors, 8, 0, dot, 40)
    approx = lambda q, k: hnsw_search(graph, q, k, max(ef, k), counted)
    subset = {k: v for k, v in vectors.items() if matches(meta[k], where)}
    gold = exact_gold(subset, held_q, K, dot)
    print(f"\n  Filter {where} ({share:.0%} of the vectors), k = {K}:")
    print(f"  {'method':<30} {'rows back':>9} {'recall':>7} {'work':>7}")
    for name, search in (
            ("pre-filter, exact", lambda q, k: pre_filter_search(q, vectors, meta, where, k, counted)),
            ("post-filter, hnsw top k", lambda q, k: post_filter_search(approx, meta, where, q, k)),
            ("post-filter, over-fetch", lambda q, k: overfetch_search(approx, meta, where, q, k, N))):
        back = sum(len(search(q, K)) for q in held_q) / len(held_q)
        print(f"  {name:<30} {back:>9.1f} {mean_recall(search, held_q, gold, K):>7.3f} "
              f"{work_per_query(search, held_q, K, counted):>7.0f}")

    from compare import choose
    print(f"\n  At recall >= {TARGET - 0.05:.2f}: least work {choose(rows, TARGET - 0.05, 'work')}, "
          f"fewest bytes {choose(rows, TARGET - 0.05, 'bytes')}, fastest here {choose(rows, TARGET - 0.05, 'ms')}")
    print()


if __name__ == "__main__":
    try:
        main()
    except NotImplementedError as exc:
        not_yet(exc)
