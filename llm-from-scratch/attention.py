"""
Attention: each token looks back and takes a weighted average of what it finds.

Four small steps: score every key, hide the future, mix the values, put them together.

One head, plain lists, so that every number is visible. The model later uses the same
steps on NumPy arrays.

DESIGN DECISION — when does the mask apply?
  Zeroing weights after the softmax leaves rows that no longer sum to 1.
  CHOSEN: scores become -inf before the softmax, and the rest share the full weight.
"""

import math
from typing import List

from sampling import softmax

Rows = List[List[float]]


def scores(query: List[float], keys: Rows) -> List[float]:
    """How well `query` matches each key: dot product divided by sqrt(d)."""
    # TODO: stage 19: How relevant is each token?
    raise NotImplementedError("scores")


def mask_future(rows: Rows) -> Rows:
    """Row i holds the scores of token i. Scores of later tokens become -inf.

    Returns new rows.
    """
    # TODO: stage 20: No peeking
    raise NotImplementedError("mask_future")


def mix(weights: List[float], values: Rows) -> List[float]:
    """The weighted sum of the value rows."""
    # TODO: stage 21: A weighted average
    raise NotImplementedError("mix")


def attention(Q: Rows, K: Rows, V: Rows) -> Rows:
    """One output row per query, each looking only at itself and earlier tokens."""
    # TODO: stage 22: Attention
    raise NotImplementedError("attention")


if __name__ == "__main__":
    X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
    for row in attention(X, X, X):
        print([round(x, 3) for x in row])
