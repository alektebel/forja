"""
Wide layers: every machine works on the same rows, with a part of each layer.

A layer that is too large for one machine is cut between its two multiplications. The
machines need no message in the middle, only one sum at the end.

DESIGN DECISION — how do you cut an attention?
  Heads do not talk to each other.
  CHOSEN: some heads for each machine. Think is cut in the same way, between its neurons.
"""

import numpy as np

from model import LETTERS
from talk import all_gather, slices, total

COLUMNS = {"query", "key", "value", "up", "scores"}     # cut from left to right
ROWS = {"out", "down", "table"}                         # cut from top to bottom


def cut(w, rank, size):
    """My part of one layer. What is in neither COLUMNS nor ROWS stays whole."""
    # TODO: stage 37: Cut the layer itself
    raise NotImplementedError("cut")


async def forward(me, layer, w, x):
    """One Attention or Think, with my part w. Returns (whole output, what I saved)."""
    # TODO: stage 38: One sum at the end
    raise NotImplementedError("forward")


async def share_gain(me, grads):
    """`gain` is whole on every machine, but each found only a part of its gradient."""
    # TODO: stage 39: The one that is not cut
    raise NotImplementedError("share_gain")


async def backward(me, layer, w, saved, g):
    """Back through forward. Returns (whole gradient of x, gradients of my part)."""
    # TODO: stage 40: The mirror
    raise NotImplementedError("backward")


async def look_up(me, table, ids):
    """The rows of the whole table for these ids. I have only my rows of it."""
    # TODO: stage 41: A table in pieces
    raise NotImplementedError("look_up")


def look_up_back(me, table, ids, g):
    """The gradient of my rows of the table."""
    # TODO: stage 42: Back to the table
    raise NotImplementedError("look_up_back")


async def log_sum(me, scores):
    """log(sum(exp(scores))) over the last axis of the whole scores. I have some columns."""
    # TODO: stage 43: Sum up without seeing
    raise NotImplementedError("log_sum")


async def loss(me, scores, y):
    """cross_entropy with my columns of the scores. Returns (loss, gradient of my columns)."""
    # TODO: stage 44: The loss in pieces
    raise NotImplementedError("loss")


async def forward_all(me, layers, params, x):
    """Returns (my columns of the scores, what each layer saved)."""
    # TODO: stage 45: All layers, all wide
    raise NotImplementedError("forward_all")


async def backward_all(me, layers, params, saved, g):
    """g is the gradient of my scores. Returns the gradients of my part of each layer."""
    # TODO: stage 46: All the way back
    raise NotImplementedError("backward_all")
