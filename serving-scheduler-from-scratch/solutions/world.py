"""
Provided world for the serving-scheduler course — NOT an exercise.

Discrete iteration simulator: one scheduler step is one tick; work is counted
in tokens against TOKEN_BUDGET. No GPU, no network, no wall clock.

DESIGN DECISION — tokens against a budget, not FLOPs.
  A real forward has different cost for prefill vs decode, but the *scheduling*
  lesson (padding waste, iteration-level swap, chunked prefill vs ITL) shows up
  as soon as an iteration has a finite token capacity. CHOSEN: one budgeted
  token == one unit of work, so checks stay integer and deterministic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

TOKEN_BUDGET = 8


@dataclass(frozen=True)
class Request:
    """A single generation job with fixed lengths (no sampling)."""

    req_id: str
    arrive: int
    prompt_len: int
    output_len: int

    def __post_init__(self) -> None:
        if self.arrive < 0:
            raise ValueError(f"{self.req_id}: arrive must be >= 0")
        if self.prompt_len < 1:
            raise ValueError(f"{self.req_id}: prompt_len must be >= 1")
        if self.output_len < 1:
            raise ValueError(f"{self.req_id}: output_len must be >= 1")


@dataclass
class Active:
    """Mutable per-request state while the request is in the engine."""

    req: Request
    prompt_done: int = 0
    output_done: int = 0
    first_token_at: Optional[int] = None
    itls: List[int] = field(default_factory=list)
    _last_token_at: Optional[int] = None

    @property
    def prefilling(self) -> bool:
        return self.prompt_done < self.req.prompt_len

    @property
    def decoding(self) -> bool:
        return (not self.prefilling) and self.output_done < self.req.output_len

    @property
    def finished(self) -> bool:
        return (not self.prefilling) and self.output_done >= self.req.output_len

    @property
    def prompt_remaining(self) -> int:
        return self.req.prompt_len - self.prompt_done


@dataclass
class ReqStats:
    req_id: str
    arrive: int
    first_token_at: int
    finish_at: int
    itls: List[int]

    @property
    def ttft(self) -> int:
        return self.first_token_at - self.arrive


@dataclass
class RunResult:
    """Aggregate of one scheduler run."""

    ticks: int
    useful_tokens: int
    processed_tokens: int
    per_request: List[ReqStats]
    notes: Dict[str, int] = field(default_factory=dict)

    @property
    def wasted_tokens(self) -> int:
        return self.processed_tokens - self.useful_tokens

    @property
    def waste_ratio_bp(self) -> int:
        """Waste in basis points of processed tokens (0..10000)."""
        if self.processed_tokens == 0:
            return 0
        return (10000 * self.wasted_tokens) // self.processed_tokens

    @property
    def useful_per_tick_bp(self) -> int:
        """Useful tokens per tick in basis points (×10000 / ticks)."""
        if self.ticks == 0:
            return 0
        return (10000 * self.useful_tokens) // self.ticks


def workload(*triples: Tuple[str, int, int, int]) -> List[Request]:
    """Build requests from (req_id, arrive, prompt_len, output_len)."""
    return [Request(*t) for t in triples]


def record_token(active: Active, tick: int) -> None:
    """Mark that `active` emitted (or completed prefill toward) a visible step.

    First output token sets TTFT. Subsequent output tokens record ITL as the
    gap since the previous output token.
    """
    if active.output_done == 1 and active.first_token_at is None:
        active.first_token_at = tick
        active._last_token_at = tick
    elif active.output_done > 1:
        assert active._last_token_at is not None
        active.itls.append(tick - active._last_token_at)
        active._last_token_at = tick


def finish_stats(active: Active, tick: int) -> ReqStats:
    assert active.first_token_at is not None, f"{active.req.req_id} finished without a first token"
    return ReqStats(
        req_id=active.req.req_id,
        arrive=active.req.arrive,
        first_token_at=active.first_token_at,
        finish_at=tick,
        itls=list(active.itls),
    )


def useful_of(req: Request) -> int:
    """Tokens that actually belong to the request (no padding)."""
    return req.prompt_len + req.output_len
