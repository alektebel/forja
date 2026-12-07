"""
Continuous (iteration-level) batching with ragged token accounting.

DESIGN DECISION — pad to a rectangle, or charge only real tokens?
  Rectangular continuous-with-padding still wastes when a new prefill joins
  decodes. Ragged accounting (HF continuous batching) charges only tokens that
  exist. CHOSEN: ragged + iteration-level admit/finish. Prefill runs only when
  the *entire* prompt fits in the remaining budget; prompts larger than the
  budget are a limit case deferred to `chunked.py`.

Algorithm each tick (decode-first, unchunked prefill):
  1. Admit every request with arrive <= tick into the waiting queue.
  2. Spend budget on 1 decode token per decoding request.
  3. Spend remaining budget on full prefills that fit.
  4. Remove finished; advance one tick (jump to next arrival if idle).

Source: HF continuous_batching § continuous; Modular continuous batching.
"""

from __future__ import annotations

from typing import List, Sequence

from world import (
    TOKEN_BUDGET,
    Active,
    Request,
    RunResult,
    finish_stats,
    record_token,
)


def run_continuous(
    requests: Sequence[Request],
    budget: int = TOKEN_BUDGET,
    max_ticks: int = 100_000,
) -> RunResult:
    # TODO: Decode-first ragged loop; refuse prompt_len > budget; swap finished; no padding
    raise NotImplementedError("run_continuous")


if __name__ == "__main__":
    from world import workload
    from static import run_static

    reqs = workload(
        ("short", 0, 2, 2),
        ("long", 0, 2, 8),
    )
    s = run_static(reqs, batch_size=2, budget=8)
    c = run_continuous(reqs, budget=8)
    print(f"static  useful/tick_bp={s.useful_per_tick_bp} waste_bp={s.waste_ratio_bp}")
    print(f"contin  useful/tick_bp={c.useful_per_tick_bp} waste_bp={c.waste_ratio_bp}")
    assert c.wasted_tokens == 0, "ragged continuous should not pad"
    assert c.useful_per_tick_bp >= s.useful_per_tick_bp
    print("ok")
