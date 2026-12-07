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
    if budget < 1:
        raise ValueError("budget must be >= 1")
    for r in requests:
        if r.prompt_len > budget:
            raise ValueError(
                f"{r.req_id}: prompt_len {r.prompt_len} > budget {budget}; "
                "use run_chunked for prompts that need splitting"
            )

    pending = sorted(requests, key=lambda r: (r.arrive, r.req_id))
    waiting: List[Request] = []
    active: List[Active] = []
    done = []
    tick = 0
    useful = 0
    processed = 0
    pi = 0

    while True:
        if tick > max_ticks:
            raise RuntimeError("continuous scheduler exceeded max_ticks")

        while pi < len(pending) and pending[pi].arrive <= tick:
            waiting.append(pending[pi])
            pi += 1

        if not waiting and not active and pi >= len(pending):
            break

        if not waiting and not active and pi < len(pending):
            tick = pending[pi].arrive
            continue

        remaining = budget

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

        still_waiting: List[Request] = []
        for req in waiting:
            if remaining <= 0:
                still_waiting.append(req)
                continue
            if req.prompt_len <= remaining:
                a = Active(req=req)
                a.prompt_done = req.prompt_len
                remaining -= req.prompt_len
                processed += req.prompt_len
                useful += req.prompt_len
                active.append(a)
            else:
                still_waiting.append(req)
        waiting = still_waiting
        active = [a for a in active if not a.finished]

        tick += 1

    return RunResult(
        ticks=tick,
        useful_tokens=useful,
        processed_tokens=processed,
        per_request=done,
        notes={"policy": 0},  # 0 = continuous unchunked
    )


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
