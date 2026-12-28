"""
Sampling: turn a row of scores ("logits") into one chosen token.

DESIGN DECISION — do the filters work on scores or on probabilities?
  Filtering probabilities means renormalising after every filter.
  CHOSEN: scores in, scores out. A dropped token becomes -inf, and the single
  softmax at the end gives it exactly zero.

DESIGN DECISION — where does the randomness come from?
  CHOSEN: `draw` receives the random number. It is a pure function, so a test can
  ask it about the exact edge between two tokens.

Ties go to the smallest index everywhere.
"""

import math
from random import Random
from typing import List, Optional

DROPPED = float("-inf")


def softmax(logits: List[float]) -> List[float]:
    """Positive numbers that sum to 1, in the same order as `logits`."""
    # TODO: stage 9: Scores become probabilities
    raise NotImplementedError("softmax")


def greedy(logits: List[float]) -> int:
    """The index of the largest score; the smallest index on a tie."""
    # TODO: stage 10: Take the best token
    raise NotImplementedError("greedy")


def apply_temperature(logits: List[float], temperature: float) -> List[float]:
    """Divide every score by `temperature`. ValueError unless it is positive."""
    # TODO: stage 11: Bold or careful
    raise NotImplementedError("apply_temperature")


def top_k(logits: List[float], k: int) -> List[float]:
    """Keep the `k` largest scores; the rest become DROPPED. Returns a new list."""
    # TODO: stage 12: Keep the k best
    raise NotImplementedError("top_k")


def top_p(logits: List[float], p: float) -> List[float]:
    """Keep the fewest top tokens whose probabilities add up to at least `p`.

    Returns a new list.
    """
    # TODO: stage 13: Keep enough probability
    raise NotImplementedError("top_p")


def draw(probs: List[float], r: float) -> int:
    """The token whose slice of [0, 1) contains `r`; slices are laid out in order."""
    # TODO: stage 14: Roll the dice
    raise NotImplementedError("draw")


def sample(logits: List[float], rng: Random, temperature: float = 1.0,
           k: Optional[int] = None, p: Optional[float] = None) -> int:
    """Temperature, then top-k, then top-p, then one draw with rng.random().

    Temperature 0 means greedy. `k` or `p` of None skips that filter.
    """
    # TODO: stage 15: One function to choose
    raise NotImplementedError("sample")


if __name__ == "__main__":
    logits = [2.0, 1.0, 0.5, -1.0]
    print("probabilities:", [round(x, 3) for x in softmax(logits)])
    rng = Random(0)
    print("ten samples:  ", [sample(logits, rng, k=3) for _ in range(10)])
