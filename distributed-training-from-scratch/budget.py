"""
The budget: which way fits into the machines that you have?

DESIGN DECISION — the way with the least memory, always?
  It sends the most, and is the hardest to repair.
  CHOSEN: the simplest one that fits.
"""

WAYS = ("copies", "share_update", "share_gradient", "shards")


def memory(sizes, machines, way):
    """Numbers that each machine keeps. `sizes`: how many weights each layer has."""
    # TODO: stage 70: What does it cost?
    raise NotImplementedError("memory")


def choose(sizes, machines, room):
    """The first of WAYS that needs at most `room` numbers for each machine, or None."""
    # TODO: stage 71: The simplest one that fits
    raise NotImplementedError("choose")
