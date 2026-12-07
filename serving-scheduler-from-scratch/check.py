"""
Progress checker for serving-scheduler-from-scratch.

    python3 check.py            # stop at first gap
    python3 check.py 4          # only step 4
    python3 check.py 4 6        # steps 4 through 6
    python3 check.py --all      # every step

Nothing here imports solutions/. It tests YOUR code.
"""

from __future__ import annotations

import pathlib
import shutil
import sys
import traceback
from typing import Callable, List, Tuple

sys.dont_write_bytecode = True
shutil.rmtree(pathlib.Path(__file__).parent / "__pycache__", ignore_errors=True)

PASS, FAIL, TODO, ERROR = "PASS", "FAIL", "TODO", "ERROR"
GREEN, RED, YELLOW, GREY, BOLD, RESET = (
    "\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[1m", "\033[0m")


def check_static_waste() -> None:
    from world import workload
    from static import run_static

    # Equal lengths: little structural waste beyond finished-slot on last steps
    # Unequal: padding Dominates.
    reqs = workload(("a", 0, 2, 2), ("b", 0, 8, 2))
    r = run_static(reqs, batch_size=2, budget=8)
    assert r.processed_tokens > r.useful_tokens, (
        "static batching pads prompts to the batch max and still charges B "
        "decode slots after short requests finish. processed must exceed useful. "
        f"got processed={r.processed_tokens} useful={r.useful_tokens}"
    )
    # Padding alone: 2*(8-2)=12 prompt pad slots if outputs equal… outputs both 2
    # so decode waste is 0 for finished-slot if both finish together. Prompt pad = 6*1? 
    # B=2, pad_prompt=8 → prefill slots=16, useful prompt=10 → waste >= 6
    assert r.wasted_tokens >= 6, (
        "with prompts 2 and 8, rectangular prefill is 2*8=16 slots but only "
        f"10 prompt tokens are real — expect waste >= 6, got {r.wasted_tokens}"
    )


def check_static_waits_for_batch() -> None:
    from world import workload
    from static import run_static

    reqs = workload(("early", 0, 2, 1), ("late", 10, 2, 1))
    r = run_static(reqs, batch_size=2, budget=8)
    by = {s.req_id: s for s in r.per_request}
    assert by["early"].first_token_at >= 10, (
        "static waits until the batch is full. early arrived at 0 but the pair "
        "only forms at late's arrive=10, so TTFT cannot start before that. "
        f"first_token_at={by['early'].first_token_at}"
    )


def check_dynamic_window() -> None:
    from dynamic import form_dynamic_batches
    from world import workload

    # b arrives at exactly arrive-first == window (2). Split only when *greater*
    # than window — equality must still join.
    reqs = workload(("a", 0, 2, 1), ("b", 2, 2, 1), ("c", 10, 2, 1))
    batches = form_dynamic_batches(reqs, batch_size=4, window=2)
    ids = [[r.req_id for r in b] for b in batches]
    assert ids[0] == ["a", "b"], (
        "flush when next.arrive - first.arrive > window, not >=. "
        "b at t=2 with window=2 must still join a. "
        f"got {ids}"
    )
    assert ids[1] == ["c"], (
        "c arrives at 10, more than window after a's arrive=0, so it must start "
        f"a new batch. got {ids}"
    )


def check_dynamic_still_waits_for_slowest() -> None:
    from world import workload
    from dynamic import run_dynamic

    # Same sealed batch: short output must finish when the long one does.
    reqs = workload(("short", 0, 2, 1), ("long", 0, 2, 8))
    r = run_dynamic(reqs, batch_size=2, window=5, budget=8)
    by = {s.req_id: s for s in r.per_request}
    assert by["short"].finish_at == by["long"].finish_at, (
        "dynamic batching only changes *admission*. Once sealed, execution is "
        "still batch-level: short waits for long. "
        f"short finish={by['short'].finish_at} long finish={by['long'].finish_at}"
    )


def check_continuous_no_pad() -> None:
    from world import workload
    from continuous import run_continuous
    from static import run_static

    reqs = workload(("short", 0, 2, 2), ("long", 0, 2, 8))
    c = run_continuous(reqs, budget=8)
    s = run_static(reqs, batch_size=2, budget=8)
    assert c.wasted_tokens == 0, (
        "ragged continuous charges only real tokens — waste must be 0, "
        f"got {c.wasted_tokens}"
    )
    assert c.processed_tokens == c.useful_tokens
    assert s.wasted_tokens > 0
    # Short should finish before long under continuous swap
    by = {x.req_id: x for x in c.per_request}
    assert by["short"].finish_at < by["long"].finish_at, (
        "continuous must release short when it ends instead of holding the "
        f"slot until long finishes. short={by['short'].finish_at} "
        f"long={by['long'].finish_at}"
    )


def check_continuous_rejects_huge_prompt() -> None:
    from world import workload
    from continuous import run_continuous

    reqs = workload(("huge", 0, 20, 1))
    try:
        run_continuous(reqs, budget=8)
    except ValueError as exc:
        assert "chunked" in str(exc).lower() or "budget" in str(exc).lower(), (
            f"error should point at chunked/budget, got {exc!r}"
        )
    else:
        raise AssertionError(
            "prompts larger than the budget cannot start under unchunked "
            "continuous — raise ValueError and tell the learner to use chunked"
        )


def check_chunked_ttft_after_prefill() -> None:
    from world import workload
    from chunked import run_chunked

    reqs = workload(("only", 0, 10, 2))
    r = run_chunked(reqs, max_chunk=4, budget=8)
    s = r.per_request[0]
    # 10 prompt tokens with max_chunk=4 budget=8 → at least 2 prefill ticks
    # before any output token.
    assert s.first_token_at >= 2, (
        "TTFT is the first *output* token. With prompt 10, chunk 4, budget 8, "
        "prefill needs multiple ticks before decode. "
        f"first_token_at={s.first_token_at} ttft={s.ttft}"
    )
    assert s.ttft == s.first_token_at - s.arrive


def check_chunked_interleaves_decode() -> None:
    from world import workload
    from chunked import run_chunked

    # Fat prefill + tiny decode stream sharing the budget.
    reqs = workload(("fat", 0, 20, 1), ("tiny", 0, 1, 6))
    r = run_chunked(reqs, max_chunk=4, budget=8)
    by = {s.req_id: s for s in r.per_request}
    assert len(by["tiny"].itls) >= 1
    assert max(by["tiny"].itls) <= 2, (
        "decode-first should keep tiny's ITL small while fat prefills. "
        f"itls={by['tiny'].itls}"
    )
    # max_chunk=4 ⇒ fat needs at least ceil(20/4)=5 prefill ticks before
    # its first output token (decode-first still leaves budget for chunks).
    assert by["fat"].first_token_at >= 5, (
        "max_chunk must cap prefill tokens per tick. Ignoring it lets fat "
        "consume the whole remainder and finish prefill too early. "
        f"fat.first_token_at={by['fat'].first_token_at}"
    )


def check_fairness_starvation_curve() -> None:
    from world import workload
    from fairness import DECODE_FIRST, PREFILL_FIRST, starvation_curve

    reqs = workload(("stream", 0, 1, 12), ("fat", 2, 16, 1))
    curve = starvation_curve(reqs, max_chunk=8, budget=8)
    assert len(curve) == 2
    for row in curve:
        assert len(row) == 3 and row[0] in (DECODE_FIRST, PREFILL_FIRST), row
        # useful_per_tick_bp is typically >> max_ITL (thousands vs single digits)
        assert row[1] > 100, (
            "starvation_curve row must be (policy, useful_per_tick_bp, max_ITL); "
            f"useful_per_tick_bp looks swapped or missing: {row}"
        )
    by = {name: (u, m) for name, u, m in curve}
    assert by[PREFILL_FIRST][1] >= by[DECODE_FIRST][1], (
        "on this trace prefill-first must not beat decode-first on max ITL — "
        "that is the starvation curve. "
        f"prefill_first max_ITL={by[PREFILL_FIRST][1]} "
        f"decode_first max_ITL={by[DECODE_FIRST][1]}"
    )


def check_metrics_summary() -> None:
    from world import workload
    from continuous import run_continuous
    from static import run_static
    from metrics import mean_itl, mean_ttft, summarise

    c = run_continuous(workload(("a", 0, 2, 4), ("b", 0, 2, 4)), budget=8)
    sc = summarise(c)
    assert sc["wasted_tokens"] == 0
    assert sc["n_requests"] == 2
    assert sc["mean_ttft"] == mean_ttft(c)
    assert sc["mean_itl"] == mean_itl(c)
    assert sc["useful_per_tick_bp"] == c.useful_per_tick_bp

    # Static has real waste — summarise must not zero it out.
    st = run_static(workload(("a", 0, 2, 2), ("b", 0, 8, 2)), batch_size=2, budget=8)
    ss = summarise(st)
    assert ss["wasted_tokens"] == st.wasted_tokens and ss["wasted_tokens"] > 0, (
        "summarise must report result.wasted_tokens, not 0. "
        f"got {ss['wasted_tokens']} expected {st.wasted_tokens}"
    )
    assert ss["waste_ratio_bp"] == st.waste_ratio_bp


CHECKS: List[Tuple[str, str, Callable[[], None]]] = [
    ("static.py", "padding and finished slots are waste", check_static_waste),
    ("static.py", "batch waits for the last arrival", check_static_waits_for_batch),
    ("dynamic.py", "window splits admission batches", check_dynamic_window),
    ("dynamic.py", "sealed batch still waits for slowest", check_dynamic_still_waits_for_slowest),
    ("continuous.py", "ragged: no pad; short finishes early", check_continuous_no_pad),
    ("continuous.py", "prompt > budget refused", check_continuous_rejects_huge_prompt),
    ("chunked.py", "TTFT only after last prompt chunk", check_chunked_ttft_after_prefill),
    ("chunked.py", "decode-first keeps stream ITLs small", check_chunked_interleaves_decode),
    ("fairness.py", "prefill-first raises max ITL (starvation)", check_fairness_starvation_curve),
    ("metrics.py", "integer summary of TTFT/ITL/waste", check_metrics_summary),
]


def run_one(check: Callable[[], None]) -> Tuple[str, str]:
    try:
        check()
        return PASS, ""
    except NotImplementedError as exc:
        where = ""
        for frame in reversed(traceback.extract_tb(sys.exc_info()[2])):
            if frame.filename.endswith(".py") and "check.py" not in frame.filename:
                where = f"{frame.filename.split('/')[-1]}:{frame.lineno} in {frame.name}()"
                break
        return TODO, (str(exc) or where)
    except AssertionError as exc:
        return FAIL, str(exc) or "assertion failed"
    except Exception as exc:  # noqa: BLE001
        where = ""
        for frame in reversed(traceback.extract_tb(sys.exc_info()[2])):
            if "check.py" not in frame.filename:
                where = (f"\n      at {frame.filename.split('/')[-1]}:"
                         f"{frame.lineno} in {frame.name}()")
                break
        return ERROR, f"{type(exc).__name__}: {exc}{where}"


def main(argv: List[str]) -> int:
    keep_going = "--all" in argv
    wanted = [int(a) for a in argv if a.isdigit()]
    if len(wanted) > 1:
        wanted = list(range(min(wanted), max(wanted) + 1))

    print(f"\n{BOLD}Serving Scheduler From Scratch — progress check{RESET}")
    print(f"{GREY}implement the templates, re-run after each step{RESET}\n")

    passed = failed = todo = 0
    first_gap = None

    for index, (filename, title, check) in enumerate(CHECKS, start=1):
        if wanted and index not in wanted:
            continue
        status, detail = run_one(check)
        if status == PASS:
            passed += 1
            print(f"  {GREEN}✓{RESET} {index:>2}. {filename:<14} {title}")
        elif status == TODO:
            todo += 1
            first_gap = first_gap or index
            print(f"  {GREY}·{RESET} {index:>2}. {filename:<14} {title}")
            print(f"      {GREY}not implemented yet"
                  f"{(' — ' + detail) if detail else ''}{RESET}")
            if not keep_going and not wanted:
                remaining = len(CHECKS) - index
                if remaining:
                    print(f"\n  {GREY}({remaining} later checks not run; "
                          f"use --all to run them anyway){RESET}")
                break
        else:
            failed += 1
            first_gap = first_gap or index
            colour = RED if status == FAIL else YELLOW
            print(f"  {colour}✗{RESET} {index:>2}. {filename:<14} {title}")
            for line in detail.splitlines():
                print(f"      {colour}{line}{RESET}")

    total = len(wanted) if wanted else len(CHECKS)
    print(f"\n  {passed}/{total} passing", end="")
    if failed:
        print(f", {RED}{failed} failing{RESET}", end="")
    if todo:
        print(f", {GREY}{todo} to write{RESET}", end="")
    print()

    if passed == len(CHECKS) and not wanted:
        print(f"\n  {GREEN}{BOLD}All checks pass — you built the scheduler ladder.{RESET}")
        print(f"  {GREY}Run each solutions/*.py demo, then read the starvation curve.{RESET}\n")
    elif first_gap:
        filename, title, _ = CHECKS[first_gap - 1]
        print(f"\n  {BOLD}Next:{RESET} step {first_gap} — {title} ({filename})")
        print(f"  {GREY}Docstrings walk through it. Stuck? solutions/{filename}{RESET}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
