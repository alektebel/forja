"""
One machine: the training step that all others must agree with.

`layers` is the list of layers, and `params` the list of their weights: one dict of
arrays for each layer. Gradients have the same form.

DESIGN DECISION — how do you know that a distributed step is right?
  A wrong one also trains, only a little worse. Nobody sees it.
  CHOSEN: one machine is the truth. Every other way has to give the same numbers.
"""

import numpy as np

from model import cross_entropy
from talk import slices


async def forward(me, layers, params, x):
    """x through all layers. Returns (the last output, what each layer saved)."""
    # TODO: stage 9: Through all layers
    raise NotImplementedError("forward")


async def backward(me, layers, params, saved, g):
    """g back through all layers. Returns (the gradient of the input, the gradients)."""
    # TODO: stage 10: And back again
    raise NotImplementedError("backward")


async def gradients(me, layers, params, x, y):
    """Returns (loss, gradients)."""
    # TODO: stage 11: The truth
    raise NotImplementedError("gradients")


def flatten(params):
    """All arrays of all layers, one after the other in one vector."""
    # TODO: stage 12: One long vector
    raise NotImplementedError("flatten")


def unflatten(flat, shapes):
    """Undo flatten. `shapes` is like params, with a shape in place of each array."""
    # TODO: stage 13: Back into shape
    raise NotImplementedError("unflatten")


def add(grads, more, share):
    """grads + more * share, as new arrays."""
    # TODO: stage 14: Collect
    raise NotImplementedError("add")


async def accumulate(me, layers, params, x, y, parts):
    """The same as gradients, but only a few rows of x at a time."""
    # TODO: stage 15: Too large for the memory
    raise NotImplementedError("accumulate")


async def light(me, layers, params, x, y):
    """The same as gradients, but each layer saves only its input."""
    # TODO: stage 16: Compute it twice
    raise NotImplementedError("light")
