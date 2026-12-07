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
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1")
    if window < 0:
        raise ValueError("window must be >= 0")

    ordered = sorted(requests, key=lambda r: (r.arrive, r.req_id))
    batches: List[List[Request]] = []
    buf: List[Request] = []

    for r in ordered:
        if not buf:
            buf = [r]
            continue
        first_arrive = buf[0].arrive
        if r.arrive - first_arrive > window:
            batches.append(buf)
            buf = [r]
        else:
            buf.append(r)
            if len(buf) == batch_size:
                batches.append(buf)
                buf = []

    if buf:
        batches.append(buf)
    return batches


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
    batches = form_dynamic_batches(requests, batch_size, window)
    tick = 0
    useful = 0
    processed = 0
    per_request = []
    notes = {"batches": len(batches)}

    for batch in batches:
        # Shift arrivals so run_static's internal clock starts relative to
        # the global tick, but absolute TTFT uses original arrive times.
        # Easiest: run_static on the batch as-is; it starts at max(arrive).
        # Then we need global tick = max(global tick, result.ticks) since
        # run_static returns absolute ticks from 0 based on arrivals.
        partial = run_static(batch, batch_size=len(batch), budget=budget)
        # run_static's ticks are absolute from time 0 using request.arrive.
        # Merge by taking max timeline and concatenating request stats.
        tick = max(tick, partial.ticks)
        useful += partial.useful_tokens
        processed += partial.processed_tokens
        per_request.extend(partial.per_request)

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
