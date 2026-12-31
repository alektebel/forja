"""
Talking: what machines do together before they can train together.

Every function here is called by all machines at the same time, each with its own `me`.

DESIGN DECISION — a tree or a ring?
  A tree has few steps, but each step carries everything. A ring has many steps, but
  each one carries only a small piece.
  CHOSEN: both. `total` takes the tree for short arrays and the ring for long ones.
"""

import numpy as np

SHORT = 100             # numbers. Below this, waiting costs more than sending


async def shift(me, x):
    """Send x to the machine on the right, and return what comes from the left."""
    # TODO: stage 1: Pass it on
    raise NotImplementedError("shift")


async def broadcast(me, x):
    """Everybody returns the x of machine 0."""
    # TODO: stage 2: One tells everybody
    raise NotImplementedError("broadcast")


async def reduce(me, x):
    """Machine 0 returns the sum of all x. The others return None."""
    # TODO: stage 3: Everybody tells one
    raise NotImplementedError("reduce")


def slices(length, parts):
    """`parts` slices that cover range(length), in order. Longer ones come first."""
    # TODO: stage 4: Fair pieces
    raise NotImplementedError("slices")


async def reduce_scatter(me, x):
    """Returns my piece of the sum of all x. x is a vector."""
    # TODO: stage 5: A ring that adds
    raise NotImplementedError("reduce_scatter")


async def all_gather(me, piece):
    """Everybody returns all pieces, joined in the order of the machines."""
    # TODO: stage 6: A ring that collects
    raise NotImplementedError("all_gather")


async def all_reduce(me, x):
    """Everybody returns the sum of all x. x is a vector."""
    # TODO: stage 7: The most famous one
    raise NotImplementedError("all_reduce")


async def total(me, x):
    """Everybody returns the sum of all x: an array of any shape."""
    # TODO: stage 8: Short or long?
    raise NotImplementedError("total")
