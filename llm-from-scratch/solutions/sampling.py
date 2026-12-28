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
    top = max(logits)
    powers = [math.exp(x - top) for x in logits]
    total = sum(powers)
    return [p / total for p in powers]


def greedy(logits: List[float]) -> int:
    """The index of the largest score; the smallest index on a tie."""
    return logits.index(max(logits))


def apply_temperature(logits: List[float], temperature: float) -> List[float]:
    """Divide every score by `temperature`. ValueError unless it is positive."""
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    return [x / temperature for x in logits]


def top_k(logits: List[float], k: int) -> List[float]:
    """Keep the `k` largest scores; the rest become DROPPED. Returns a new list."""
    order = sorted(range(len(logits)), key=lambda i: (-logits[i], i))
    keep = set(order[:k])
    return [x if i in keep else DROPPED for i, x in enumerate(logits)]


def top_p(logits: List[float], p: float) -> List[float]:
    """Keep the fewest top tokens whose probabilities add up to at least `p`.

    Returns a new list.
    """
    probs = softmax(logits)
    order = sorted(range(len(logits)), key=lambda i: (-logits[i], i))
    keep, total = set(), 0.0
    for i in order:
        keep.add(i)
        total += probs[i]
        if total >= p:
            break
    return [x if i in keep else DROPPED for i, x in enumerate(logits)]


def draw(probs: List[float], r: float) -> int:
    """The token whose slice of [0, 1) contains `r`; slices are laid out in order."""
    edge, last = 0.0, 0
    for i, p in enumerate(probs):
        if p > 0:
            last = i
        edge += p
        if r < edge:
            return i
    return last         # rounding left the edges a hair below 1


def sample(logits: List[float], rng: Random, temperature: float = 1.0,
           k: Optional[int] = None, p: Optional[float] = None) -> int:
    """Temperature, then top-k, then top-p, then one draw with rng.random().

    Temperature 0 means greedy. `k` or `p` of None skips that filter.
    """
    if temperature == 0:
        return greedy(logits)
    logits = apply_temperature(logits, temperature)
    if k is not None:
        logits = top_k(logits, k)
    if p is not None:
        logits = top_p(logits, p)
    return draw(softmax(logits), rng.random())


if __name__ == "__main__":
    logits = [2.0, 1.0, 0.5, -1.0]
    print("probabilities:", [round(x, 3) for x in softmax(logits)])
    rng = Random(0)
    print("ten samples:  ", [sample(logits, rng, k=3) for _ in range(10)])
