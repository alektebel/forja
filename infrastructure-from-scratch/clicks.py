"""
Clicks: every visit is counted, so the most popular link causes the most writes.
"""

from cache import SingleFlight


class Batcher:
    """Collects items and hands them over in groups."""

    def __init__(self, size, seconds):
        self.size, self.seconds = size, seconds
        self.items = []
        self.since = None       # when the first item of this group came

    def flush(self):
        """Given: returns the group and starts an empty one."""
        items, self.items, self.since = self.items, [], None
        return items

    def add(self, item, now):
        """Add an item. Returns the group if that fills it, else an empty list."""
        # TODO: stage 36: Collect before you write
        raise NotImplementedError("Batcher.add")

    def tick(self, now):
        """Returns the group if its first item has waited `seconds`, else an empty list."""
        # TODO: stage 37: Do not wait for ever
        raise NotImplementedError("Batcher.tick")


def bump(rows, code, clicks, shards, r):
    """Add `clicks` to one of the rows (code, 0) ... (code, shards - 1).

    `r` is a random number from 0 up to, but not including, 1. It decides which row.
    """
    # TODO: stage 38: Split a busy counter
    raise NotImplementedError("bump")


def total(rows, code, shards):
    """All the clicks of a code. A row that was never written counts as 0."""
    # TODO: stage 39: Add it up again
    raise NotImplementedError("total")


class Once:
    """A client that hears nothing asks again, with the same key. Do the work once."""

    def __init__(self, sim):
        self.flights = SingleFlight(sim)
        self.asked = {}         # key -> the request that came with it
        self.done = {}          # key -> the result

    async def run(self, key, request, work):
        """The result of `await work()`, done once per key and then remembered.

        ValueError if the key came before with another request. Failures are not remembered.
        """
        # TODO: stage 40: The same request twice
        raise NotImplementedError("Once.run")
