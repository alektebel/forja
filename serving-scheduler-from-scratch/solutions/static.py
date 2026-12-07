"""
Static batching — fixed-size rectangular batches.

DESIGN DECISION — wait for a full batch, then run until the slowest finishes?
  Yes: that is the static policy. The cost is (1) the first request waits for
  the B-th, (2) every sequence is padded to the batch max prompt, (3) decode
  steps still charge B tokens even after short requests have finished.
  CHOSEN: expose that waste as processed_tokens - useful_tokens so a throughput
  number that counts padding looks good and a useful-token number does not.

Source: Modular "Static batching"; HF continuous_batching § batched generation.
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
    useful_of,
)


def run_static(
    requests: Sequence[Request],
    batch_size: int,
    budget: int = TOKEN_BUDGET,
) -> RunResult:
    """Run static batching.

    Form consecutive batches of exactly `batch_size` (a final smaller batch is
    allowed). Each batch:
      - starts at the arrival tick of its last member
      - prefills a *rectangular* tensor of shape (B, max_prompt) — padding
        counts toward the budget
      - then decodes max_output steps, charging B tokens every step even for
        requests that already finished
    """
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1")
    if budget < 1:
        raise ValueError("budget must be >= 1")

    ordered = sorted(requests, key=lambda r: (r.arrive, r.req_id))
    tick = 0
    useful = 0
    processed = 0
    per_request = []
    notes = {"batches": 0}

    i = 0
    while i < len(ordered):
        batch = list(ordered[i : i + batch_size])
        i += len(batch)
        notes["batches"] += 1
        b = len(batch)

        start = max(r.arrive for r in batch)
        if tick < start:
            tick = start

        pad_prompt = max(r.prompt_len for r in batch)
        max_out = max(r.output_len for r in batch)
        actives = [Active(req=r) for r in batch]

        # --- rectangular prefill ---
        # B * pad_prompt token-slots, including padding.
        prefill_slots = b * pad_prompt
        processed += prefill_slots
        # Advance ticks by how many budget-sized iterations the slots need.
        prefill_iters = (prefill_slots + budget - 1) // budget
        tick += prefill_iters
        for a in actives:
            a.prompt_done = a.req.prompt_len
            useful += a.req.prompt_len

        # --- decode: charge B every step until max_out ---
        for step in range(1, max_out + 1):
            # One decode layer across the batch = B tokens (finished slots waste).
            need = b
            step_iters = (need + budget - 1) // budget
            tick += step_iters
            processed += need
            for a in actives:
                if a.output_done < a.req.output_len:
                    a.output_done += 1
                    useful += 1
                    record_token(a, tick)
            # Finished requests still occupy a slot in `need` above — that is
            # the waste the checker looks for.

        for a in actives:
            per_request.append(finish_stats(a, tick))

    return RunResult(
        ticks=tick,
        useful_tokens=useful,
        processed_tokens=processed,
        per_request=per_request,
        notes=notes,
    )


if __name__ == "__main__":
    from world import workload

    reqs = workload(
        ("a", 0, 2, 2),
        ("b", 0, 8, 8),
        ("c", 0, 2, 2),
        ("d", 1, 2, 2),
    )
    r = run_static(reqs, batch_size=2, budget=8)
    print(f"static ticks={r.ticks} useful={r.useful_tokens} "
          f"processed={r.processed_tokens} waste_bp={r.waste_ratio_bp}")
    assert r.processed_tokens > r.useful_tokens, "padding/finished slots must waste"
    print("ok")
