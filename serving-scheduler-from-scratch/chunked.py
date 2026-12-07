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
    # TODO: Decode-first; prefill at most max_chunk tokens per request per tick; TTFT after full prompt
    raise NotImplementedError("run_chunked")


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
