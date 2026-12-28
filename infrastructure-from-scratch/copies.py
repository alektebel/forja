"""
Copies: keep the data on several machines, so that losing one loses nothing.

An item is a pair (version, value). A version is a pair (number, writer), so two
machines that write at the same moment still have an order.
"""


def newest(items):
    """The item with the highest version. Skips None. None if nothing is left."""
    # TODO: stage 41: Which copy is right?
    raise NotImplementedError("newest")


async def write_copies(sim, replicas, key, item, need):
    """Write to all replicas at once. Done when `need` of them have it."""
    # TODO: stage 42: When is it saved?
    raise NotImplementedError("write_copies")


async def read_copies(sim, replicas, key, need):
    """Ask all replicas at once, and return the newest of the first `need` answers."""
    # TODO: stage 43: Read from enough of them
    raise NotImplementedError("read_copies")


async def repair(replicas, key):
    """Give the newest item to every replica that is behind. Returns the names of those.

    All replicas are up here.
    """
    # TODO: stage 44: Heal the one that fell behind
    raise NotImplementedError("repair")


def merge_counts(a, b):
    """Join two maps from machine to clicks. Each machine only ever raises its own number."""
    # TODO: stage 45: Two counts of the same clicks
    raise NotImplementedError("merge_counts")


def compare(a, b):
    """How do two histories relate? "same", "before" (a then b), "after" or "conflict".

    A history maps each machine to how many of its changes are included. Missing means 0.
    """
    # TODO: stage 46: Who knew what?
    raise NotImplementedError("compare")
