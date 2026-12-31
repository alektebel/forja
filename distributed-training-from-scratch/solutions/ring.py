"""
A ring: a text that is too long for one machine.

Every token looks at every other one, but each machine has only a part of the text.

DESIGN DECISION — bring all keys and values to everybody?
  Then everybody needs the memory for all of them.
  CHOSEN: they travel round, one block at a time, and leave again.
"""

import numpy as np

from talk import shift


def take_in(state, scores, v):
    """Add one block to a softmax that is not complete yet.

    state is (top, weight, mix): the best score so far, the sum of exp(score - top), and
    the sum of exp(score - top) * v.
    """
    top, weight, mix = state
    new = np.maximum(top, scores.max(-1, keepdims=True))
    p = np.exp(scores - new)
    old = np.exp(top - new)
    return new, weight * old + p.sum(-1, keepdims=True), mix * old + p @ v


async def attend(me, q, k, v):
    """softmax(q @ k.T) @ v, for my queries and everybody's keys and values."""
    state = (-np.inf, 0.0, 0.0)
    for step in range(me.size):
        state = take_in(state, q @ k.T, v)
        if step < me.size - 1:
            k, v = await shift(me, (k, v))
    top, weight, mix = state
    return mix / weight
