"""
Dynamic batching — size limit OR wait window, still batch-level completion.

DESIGN DECISION — form a batch when full OR when the window expires, but keep
static's "wait for the slowest" decode?
  Dynamic batching is often sold as fixing static's latency. It only fixes the
  *admission* wait. Once the batch is sealed, short requests still sit until the
  longest output finishes. CHOSEN: reuse static's rectangular execution so the
  checker can prove a short request's finish_at equals the batch's slowest.

Source: Modular "Dynamic batching".
"""

from __future__ import annotations

from typing import List, Sequence

from world import TOKEN_BUDGET, Request, RunResult
from static import run_static


def form_dynamic_batches(
    requests: Sequence[Request],
    batch_size: int,
    window: int,
) -> List[List[Request]]:
    """Partition arrivals into dynamic batches.

    Maintain a waiting buffer. Flush when:
      - len(buffer) == batch_size, or
      - the next arrival would make (arrival - first_in_buffer.arrive) > window
        (flush buffer first, then start a new one with the new arrival), or
      - we reach the end (flush remainder).

    Within a flush, members keep their identity; execution still uses static
    rectangular rules via `run_dynamic`.
    """
    # TODO: Flush when full or when next arrival is more than window after the first in the buffer
    raise NotImplementedError("form_dynamic_batches")


def run_dynamic(
    requests: Sequence[Request],
    batch_size: int,
    window: int,
    budget: int = TOKEN_BUDGET,
) -> RunResult:
    """Dynamic admission, static execution per sealed batch.

    Concatenate per-batch `run_static(..., batch_size=len(batch))` results
    along a shared timeline by re-running each batch through `run_static`
    with batch_size equal to that batch's length, then merging stats while
    advancing a global clock past each batch's ticks.

    Simpler approach used here: form batches, then call run_static on each
    batch with batch_size=len(batch) and merge RunResults with clock offset.
    """
    # TODO: form_dynamic_batches then run_static per sealed batch with batch_size=len(batch)
    raise NotImplementedError("run_dynamic")


if __name__ == "__main__":
    from world import workload

    reqs = workload(
        ("early", 0, 2, 2),
        ("late", 5, 2, 2),
    )
    # window=2 → early alone (late arrives too late); then late alone
    batches = form_dynamic_batches(reqs, batch_size=4, window=2)
    assert len(batches) == 2, batches
    assert [r.req_id for r in batches[0]] == ["early"]
    r = run_dynamic(reqs, batch_size=4, window=2, budget=8)
    print(f"dynamic batches={r.notes['batches']} ticks={r.ticks} "
          f"waste_bp={r.waste_ratio_bp}")
    print("ok")
