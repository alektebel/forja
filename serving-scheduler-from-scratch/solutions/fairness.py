"""
Prefill-first vs decode-first — the starvation curve.

DESIGN DECISION — maximise tokens/tick, or bound decode ITL?
  Prefill-first fills the budget with new prompt tokens before any decode.
  On a trace with a long arriving prefill beside active decodes, that policy
  can raise useful throughput while the decode's inter-token gap explodes.
  Decode-first (chunked.py default) does the opposite trade. CHOSEN: expose
  both as the same loop with a `prefer` switch so the curve is a table, not a
  slogan.

Source: Modular chunked-prefill trade-off; HF decode-then-prefill order.
"""

from __future__ import annotations

from typing import List, Sequence, Tuple

from world import (
    TOKEN_BUDGET,
    Active,
    Request,
    RunResult,
    finish_stats,
    record_token,
)

PREFILL_FIRST = "prefill_first"
DECODE_FIRST = "decode_first"


def run_policy(
    requests: Sequence[Request],
    prefer: str,
    max_chunk: int,
    budget: int = TOKEN_BUDGET,
    max_ticks: int = 100_000,
) -> RunResult:
    if prefer not in (PREFILL_FIRST, DECODE_FIRST):
        raise ValueError(f"unknown prefer={prefer!r}")
    if max_chunk < 1 or budget < 1:
        raise ValueError("max_chunk and budget must be >= 1")

    pending = sorted(requests, key=lambda r: (r.arrive, r.req_id))
    active: List[Active] = []
    done = []
    tick = 0
    useful = 0
    processed = 0
    pi = 0

    def do_decode(remaining: int) -> int:
        nonlocal useful, processed
        for a in list(active):
            if remaining <= 0:
                break
            if a.decoding:
                a.output_done += 1
                remaining -= 1
                processed += 1
                useful += 1
                record_token(a, tick)
                if a.finished:
                    done.append(finish_stats(a, tick))
                    active.remove(a)
        return remaining

    def do_prefill(remaining: int) -> int:
        nonlocal useful, processed
        for a in list(active):
            if remaining <= 0:
                break
            if a.prefilling:
                take = min(remaining, max_chunk, a.prompt_remaining)
                if take <= 0:
                    continue
                a.prompt_done += take
                remaining -= take
                processed += take
                useful += take
        return remaining

    while pi < len(pending) or active:
        if tick > max_ticks:
            raise RuntimeError("fairness scheduler exceeded max_ticks")

        while pi < len(pending) and pending[pi].arrive <= tick:
            active.append(Active(req=pending[pi]))
            pi += 1

        remaining = budget
        if prefer == DECODE_FIRST:
            remaining = do_decode(remaining)
            remaining = do_prefill(remaining)
        else:
            remaining = do_prefill(remaining)
            remaining = do_decode(remaining)

        active = [a for a in active if not a.finished]
        tick += 1
        if not active and pi < len(pending) and pending[pi].arrive > tick:
            tick = pending[pi].arrive
        if not active and pi >= len(pending):
            break

    return RunResult(
        ticks=tick,
        useful_tokens=useful,
        processed_tokens=processed,
        per_request=done,
        notes={"prefer": 0 if prefer == DECODE_FIRST else 1},
    )


def starvation_curve(
    requests: Sequence[Request],
    max_chunk: int,
    budget: int = TOKEN_BUDGET,
) -> List[Tuple[str, int, int]]:
    """Return [(policy, useful_per_tick_bp, max_ITL), ...] for both policies.

    max_ITL is the maximum inter-token latency among all decode gaps in the run.
    """
    rows = []
    for prefer in (DECODE_FIRST, PREFILL_FIRST):
        r = run_policy(requests, prefer, max_chunk=max_chunk, budget=budget)
        max_itl = 0
        for s in r.per_request:
            if s.itls:
                max_itl = max(max_itl, max(s.itls))
        rows.append((prefer, r.useful_per_tick_bp, max_itl))
    return rows


if __name__ == "__main__":
    from world import workload

    # Active short decode stream; a fat prefill arrives mid-flight.
    reqs = workload(
        ("stream", 0, 1, 12),
        ("fat", 2, 16, 1),
    )
    curve = starvation_curve(reqs, max_chunk=8, budget=8)
    print("policy              useful_bp  max_ITL")
    for name, u, m in curve:
        print(f"{name:<18} {u:>8}  {m:>7}")
    by = {n: (u, m) for n, u, m in curve}
    assert by[PREFILL_FIRST][1] >= by[DECODE_FIRST][1], \
        "prefill-first should not improve max ITL vs decode-first on this trace"
    print("ok")
