"""
The budget: which way fits into the machines that you have?

DESIGN DECISION — the way with the least memory, always?
  It sends the most, and is the hardest to repair.
  CHOSEN: the simplest one that fits.
"""

WAYS = ("copies", "share_update", "share_gradient", "shards")


def memory(sizes, machines, way):
    """Numbers that each machine keeps. `sizes`: how many weights each layer has."""
    all_ = sum(sizes)
    piece = -(-all_ // machines)
    whole = {"copies": 4, "share_update": 2, "share_gradient": 1, "shards": 0}[way]
    return whole * all_ + (4 - whole) * piece + (2 * max(sizes) if way == "shards" else 0)


def choose(sizes, machines, room):
    """The first of WAYS that needs at most `room` numbers for each machine, or None."""
    return next((way for way in WAYS if memory(sizes, machines, way) <= room), None)
