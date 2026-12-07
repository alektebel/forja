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
    # TODO: Form batches of batch_size; pad prefill to max prompt; charge B decode slots every step until max_out
    raise NotImplementedError("run_static")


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
