"""
Chunked prefill mixed with decode (decode-first / SARATHI-style).

DESIGN DECISION — emit the first token as soon as *any* prompt chunk lands?
  No. Chunked prefill is mathematically equivalent to full prefill only when
  every prompt token is in the KV cache before the first output token. TTFT
  must use the tick of the first *output* token after prompt_done == prompt_len.
  CHOSEN: refuse to decode until prefill completes; cap prefill tokens per
  request per tick at `max_chunk`.

Algorithm each tick:
  1. Admit arrivals.
  2. Decode-first: 1 token per decoding request while budget remains.
  3. Prefill: for each prefilling/waiting request, take up to min(remaining,
     max_chunk, prompt_remaining) tokens.
  4. A request with prompt_len > budget is fine: it takes several ticks.

Source: HF § chunked prefill; Modular chunked prefill / decode-maximal.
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


def run_chunked(
    requests: Sequence[Request],
    max_chunk: int,
    budget: int = TOKEN_BUDGET,
    max_ticks: int = 100_000,
) -> RunResult:
    if max_chunk < 1:
        raise ValueError("max_chunk must be >= 1")
    if budget < 1:
        raise ValueError("budget must be >= 1")

    pending = sorted(requests, key=lambda r: (r.arrive, r.req_id))
    active: List[Active] = []
    done = []
    tick = 0
    useful = 0
    processed = 0
    pi = 0

    while pi < len(pending) or active:
        if tick > max_ticks:
            raise RuntimeError("chunked scheduler exceeded max_ticks")

        while pi < len(pending) and pending[pi].arrive <= tick:
            active.append(Active(req=pending[pi]))
            pi += 1

        remaining = budget

        # Decode-first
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

        # Prefill chunks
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
        notes={"max_chunk": max_chunk},
    )


if __name__ == "__main__":
    from world import workload

    # Prompt longer than budget: unchunked continuous cannot start; chunked can.
    reqs = workload(("big", 0, 20, 2), ("tiny", 0, 1, 4))
    r = run_chunked(reqs, max_chunk=4, budget=8)
    by = {s.req_id: s for s in r.per_request}
    assert by["big"].ttft >= 0
    # tiny should get decode tokens while big is still prefilling → small ITLs
    assert by["tiny"].finish_at < by["big"].finish_at or by["tiny"].itls
    print(f"chunked ticks={r.ticks} useful={r.useful_tokens} "
          f"tiny_ttft={by['tiny'].ttft} big_ttft={by['big'].ttft}")
    print("ok")
