"""
A line: the first machine has the first layers, the last one has the last layers.

DESIGN DECISION — what do the others do while one works?
  With one large batch, all but one machine wait.
  CHOSEN: many small batches, one behind the other. Each machine goes back as soon as it
  can, so it has to keep only a few of them in memory.
"""

from model import cross_entropy
from one import add, backward, forward
from talk import slices


async def feed(me, layers, params, x):
    """My layers forward. Returns (their output, what they saved). x is for machine 0 only."""
    # TODO: stage 47: The first half of a line
    raise NotImplementedError("feed")


async def back(me, layers, params, saved, g):
    """My layers backward. Returns their gradients. g is for the last machine only."""
    # TODO: stage 48: The way back
    raise NotImplementedError("back")


def plan(rank, size, parts):
    """What this machine does: a list of ("feed", i) and ("back", i), for `parts` batches."""
    # TODO: stage 49: Keep everybody busy
    raise NotImplementedError("plan")


async def gradients(me, layers, params, x, y, parts):
    """Returns (loss, gradients) for my layers. Only the last machine knows the loss."""
    # TODO: stage 50: The line at work
    raise NotImplementedError("gradients")
