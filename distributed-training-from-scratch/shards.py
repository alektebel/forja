"""
Shards: nobody has everything. Each machine keeps one piece of every array.

Adam needs three more numbers for each weight. With copies, every machine keeps all of
them, and all copies are the same: that is memory for nothing.

DESIGN DECISION — keep whole weights, or only pieces?
  CHOSEN: step by step. First the state of Adam is cut, then the gradients, and at the
  end the weights too. Then a layer is whole only for the moment when it works.
"""

import numpy as np

from model import cross_entropy
from one import flatten, unflatten
from talk import all_gather, reduce_scatter, slices, total


async def share_update(me, flat, grad, adam, lr):
    """Each machine updates its piece of the weights. Returns all new weights.

    flat and grad are vectors with everything, adam knows only my piece.
    """
    # TODO: stage 27: Why keep it four times?
    raise NotImplementedError("share_update")


async def share_gradient(me, flat):
    """My piece of the mean of everybody's gradients. flat is one vector."""
    # TODO: stage 28: Half of the way
    raise NotImplementedError("share_gradient")


async def clip(me, piece, limit):
    """Make the whole gradient at most `limit` long. I have only a piece of it."""
    # TODO: stage 29: How long is the whole?
    raise NotImplementedError("clip")


def cut(params, rank, size):
    """My piece of each layer: a list of vectors."""
    # TODO: stage 30: Nobody has everything
    raise NotImplementedError("cut")


async def open_layer(me, piece, shape):
    """The whole weights of one layer, from everybody's pieces."""
    # TODO: stage 31: Only for a moment
    raise NotImplementedError("open_layer")


async def close_layer(me, grad):
    """My piece of the mean gradient of one layer. grad is its dict of arrays."""
    # TODO: stage 32: Only my piece
    raise NotImplementedError("close_layer")


async def forward(me, layers, pieces, shapes, x):
    """The same as one.forward, but each layer is opened only when it works."""
    # TODO: stage 33: Open, work, forget
    raise NotImplementedError("forward")


async def backward(me, layers, pieces, shapes, saved, g):
    """The same as one.backward. Returns (g, my pieces of the mean gradients)."""
    # TODO: stage 34: Open, back, close
    raise NotImplementedError("backward")


async def ahead(me, layers, pieces, shapes, x):
    """The same as forward, but the next layer is opened while this one works."""
    # TODO: stage 35: Open the next one early
    raise NotImplementedError("ahead")


async def train_step(me, layers, pieces, shapes, adam, x, y, lr, limit):
    """One step with my rows and my pieces. Returns (my loss, my new pieces)."""
    # TODO: stage 36: The whole step in pieces
    raise NotImplementedError("train_step")
