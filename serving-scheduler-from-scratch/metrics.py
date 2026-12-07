"""
Metrics over a RunResult — TTFT, ITL, useful throughput, waste.

DESIGN DECISION — report basis points instead of floats?
  Graders and mutation tests hate float noise. CHOSEN: integer basis points
  (×10000) for ratios; raw ticks for latencies. "Goodput" here means useful
  tokens / tick, not SLO-filtered goodput (that is I12).

Source: Modular key metrics; JAX Scaling Book — Inference (throughput vs latency).
"""

from __future__ import annotations

from typing import Dict, List

from world import RunResult


def mean_ttft(result: RunResult) -> int:
    """Floor of mean TTFT in ticks."""
    # TODO: Floor mean of (first_token_at - arrive)
    raise NotImplementedError("mean_ttft")


def mean_itl(result: RunResult) -> int:
    """Floor of mean ITL across all decode gaps; 0 if none."""
    # TODO: Floor mean of all ITL gaps; 0 if none
    raise NotImplementedError("mean_itl")


def max_itl(result: RunResult) -> int:
    # TODO: Max ITL gap or 0
    raise NotImplementedError("max_itl")


def summarise(result: RunResult) -> Dict[str, int]:
    """Flat int dict for demos and checks."""
    # TODO: Flat int dict: ticks, useful/processed/waste, bp ratios, mean/max TTFT/ITL, n_requests
    raise NotImplementedError("summarise")


if __name__ == "__main__":
    from world import workload
    from continuous import run_continuous

    r = run_continuous(workload(("a", 0, 2, 3), ("b", 0, 2, 3)), budget=8)
    s = summarise(r)
    print(s)
    assert s["wasted_tokens"] == 0
    assert s["n_requests"] == 2
    print("ok")
