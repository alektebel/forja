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
    # TODO: Same loop as chunked with prefer=prefill_first|decode_first ordering
    raise NotImplementedError("run_policy")


def starvation_curve(
    requests: Sequence[Request],
    max_chunk: int,
    budget: int = TOKEN_BUDGET,
) -> List[Tuple[str, int, int]]:
    """Return [(policy, useful_per_tick_bp, max_ITL), ...] for both policies.

    max_ITL is the maximum inter-token latency among all decode gaps in the run.
    """
    # TODO: Return (policy, useful_per_tick_bp, max_ITL) for decode_first then prefill_first
    raise NotImplementedError("starvation_curve")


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
