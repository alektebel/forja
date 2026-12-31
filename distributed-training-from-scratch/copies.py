"""
Copies: every machine has the whole model, and its own rows.

DESIGN DECISION — when do the gradients travel?
  After the whole backward pass, the network is quiet while all compute, and all wait
  while the network works.
  CHOSEN: in buckets. The last layers are ready first, so their bucket leaves while the
  others are still computed.
"""

import numpy as np

from model import cross_entropy, shapes
from one import flatten, forward, gradients, unflatten
from talk import total


async def average(me, grads):
    """The mean of everybody's gradients."""
    # TODO: stage 19: The mean of all
    raise NotImplementedError("average")


async def train_step(me, layers, params, adam, x, y, lr):
    """One step with my rows. Returns (the loss of all rows, the new weights)."""
    # TODO: stage 20: Train together
    raise NotImplementedError("train_step")


async def weigh(me, grads, tokens):
    """The mean over all tokens. My grads are the mean over my own `tokens`."""
    # TODO: stage 21: Who has more counts more
    raise NotImplementedError("weigh")


def buckets(sizes, limit):
    """Lists of layer numbers, from the last layer to the first, at most `limit` numbers each."""
    # TODO: stage 22: Pack the boxes
    raise NotImplementedError("buckets")


class Reducer:
    """Collects the gradients of the layers, and averages each full bucket at once."""

    def __init__(self, me, buckets):
        self.me, self.buckets = me, buckets
        self.grads = {}             # layer number -> its gradients
        self.jobs = []              # one for each bucket that has left, in order

    def launch(self):
        """Start `average` for the next buckets, as long as they are full."""
        # TODO: stage 23: Off it goes
        raise NotImplementedError("Reducer.launch")

    def ready(self, i, grad):
        """The gradients of layer i are ready. Keep them, and see if a bucket can leave."""
        # TODO: stage 24: One layer is ready
        raise NotImplementedError("Reducer.ready")

    async def finish(self):
        """Wait for all buckets. Returns the averaged gradients, from the first layer on."""
        # TODO: stage 25: Wait for the last one
        raise NotImplementedError("Reducer.finish")


async def early(me, layers, params, x, y, reducer):
    """gradients and average at the same time. Returns (my loss, averaged gradients)."""
    # TODO: stage 26: Send while you compute
    raise NotImplementedError("early")
