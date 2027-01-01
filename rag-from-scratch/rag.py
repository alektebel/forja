"""Run everything you have written on the provided documents, and print the numbers. (Given.)

    python3 rag.py

1. The chunking experiment: recall@k for several chunk sizes and overlaps, TF-IDF fixed.
2. Retrievers on the chosen chunking: TF-IDF, BM25, hybrid (RRF), hybrid + reranker.
3. Generation with llm.FakeLLM, citations checked, and every wrong answer diagnosed.
"""

import json
import pathlib
import sys
import time

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
LESSONS = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
K, DEPTH, BUDGET = 3, 10, 600
SETTINGS = [(80, 0), (80, 40), (160, 0), (160, 80), (300, 0), (300, 100), (600, 0)]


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


def main():
    import docs
    from chunks import chunk_document, sentence_chunks
    from evaluate import chunking_experiment, mean_reciprocal_rank, recall_at_k
    from index import build_index, search

    items = docs.eval_set()
    answerable = [i for i in items if i["gold"]["doc"] in docs.DOCS]
    print(f"\n  {len(docs.DOCS)} documents, 2 tenants, {len(items)} questions "
          f"({len(items) - len(answerable)} about an archived document); k = {K}\n")

    print("  1. Chunking, TF-IDF fixed, recall@3 on the answerable questions:")
    print(f"     {'size':>5} {'overlap':>7} {'chunks':>6} {'recall@3':>9} {'chars read':>10}")
    for row in chunking_experiment(docs.collection(), answerable, SETTINGS, K):
        sizes = [len(c["text"]) for d, t in docs.collection().items()
                 for c in chunk_document(d, t, row["size"], row["overlap"])]
        read = K * sum(sizes) / len(sizes)
        print(f"     {row['size']:>5} {row['overlap']:>7} {row['chunks']:>6} {row['recall']:>9.3f} {read:>10.0f}")
    chunks = [c for d, t in docs.collection().items() for c in sentence_chunks(d, t, 200)]
    by_id = {c["id"]: c for c in chunks}
    index = build_index(chunks)
    dense = lambda q, k: [cid for cid, _ in search(index, q, k)]
    print(f"     sentences, up to 200 characters: {len(chunks)} chunks, recall@3 "
          f"{recall_at_k(dense, answerable, by_id, K):.3f}, chars read "
          f"{K * sum(len(c['text']) for c in chunks) / len(chunks):.0f}")

    from bm25 import bm25_search
    from fuse import hybrid_search
    from rerank import rerank
    texts = {c["id"]: c["text"] for c in chunks}
    lexical = lambda q, k: [cid for cid, _ in bm25_search(index, q, k)]
    hybrid = lambda q, k: [cid for cid, _ in hybrid_search(index, q, k, DEPTH)]
    reranked = lambda q, k: [cid for cid, _ in rerank(q, hybrid(q, DEPTH), texts, k)]
    print(f"\n  2. Retrievers on sentence chunks (up to 200 characters), {len(answerable)} answerable questions:")
    print(f"     {'retriever':<24} {'recall@1':>8} {'recall@3':>8} {'MRR@3':>6} {'ms/q':>6}  extra work")
    for name, retrieve, extra in (("TF-IDF (exact)", dense, ""), ("BM25", lexical, ""),
                                  ("hybrid, RRF", hybrid, f"2 rankings of {DEPTH}"),
                                  ("hybrid + reranker", reranked, f"+{DEPTH} pairs scored")):
        start = time.perf_counter()
        r3 = recall_at_k(retrieve, answerable, by_id, K)
        ms = (time.perf_counter() - start) * 1e3 / len(answerable)
        print(f"     {name:<24} {recall_at_k(retrieve, answerable, by_id, 1):>8.3f} {r3:>8.3f} "
              f"{mean_reciprocal_rank(retrieve, answerable, by_id, K):>6.3f} {ms:>6.2f}  {extra}")

    from cite import bad_citations, unsupported
    from diagnose import diagnose, tally
    from generate import rag_answer
    from llm import FakeLLM
    from tenant import tenant_add, tenant_search
    from text import tf_idf, tokenize
    tenant_of = {cid: docs.DOCS[c["doc"]]["tenant"] for cid, c in by_id.items()}
    shared = sum(tenant_of[cid] != item["tenant"] for item in items for cid in reranked(item["q"], K))
    store = {}
    for cid, vector in index["vectors"].items():
        tenant_add(store, tenant_of[cid], cid, vector)
    walled = sum(tenant_of[cid] != item["tenant"] for item in items
                 for cid, _ in tenant_search(store, item["tenant"], tf_idf(tokenize(item["q"]), index["idf"]), K))
    print(f"\n  3. Tenants: in one shared index, {shared} of the {K * len(items)} chunks in the top {K} belong to "
          f"the other tenant; through tenant_search, {walled}.")
    own = {t: build_index([c for c in chunks if tenant_of[c["id"]] == t]) for t in ("alder", "birch")}

    def retrieve(item, depth):
        ix = own[item["tenant"]]
        return [cid for cid, _ in hybrid_search(ix, item["q"], depth, DEPTH)]

    llm = FakeLLM()
    print(f"\n  4. Answers, one index per tenant (FakeLLM reads the first {llm.window} sources of a "
          f"{BUDGET}-character context):")
    found = []
    for item in items:
        retrieved = retrieve(item, DEPTH)
        shown = [cid for cid, _ in rerank(item["q"], retrieved, texts, K)]
        out = rag_answer(item["q"], shown, texts, llm, BUDGET)
        context = [(cid, texts[cid]) for cid in out["context"]]
        layer = diagnose(item, by_id, retrieved, out["context"], out["answer"])
        found.append(layer)
        flags = []
        if out["cites"] and unsupported(out["answer"], context):
            flags.append("unsupported claim")
        if bad_citations(out["answer"], out["cites"], context):
            flags.append("bad citation")
        if layer != "ok" or flags:
            print(f"     {layer:<22} {item['q']}")
            print(f"     {'':<22} -> {out['answer']} {out['cites']} {', '.join(flags)}")
    print("\n     " + "   ".join(f"{layer}: {n}" for layer, n in tally(found).items()) + "\n")


if __name__ == "__main__":
    try:
        main()
    except NotImplementedError as exc:
        not_yet(exc)
