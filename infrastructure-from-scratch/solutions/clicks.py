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
        if not self.items:
            self.since = now
        self.items.append(item)
        return self.flush() if len(self.items) >= self.size else []

    def tick(self, now):
        """Returns the group if its first item has waited `seconds`, else an empty list."""
        if self.items and now - self.since >= self.seconds:
            return self.flush()
        return []


def bump(rows, code, clicks, shards, r):
    """Add `clicks` to one of the rows (code, 0) ... (code, shards - 1).

    `r` is a random number from 0 up to, but not including, 1. It decides which row.
    """
    row = (code, int(r * shards))
    rows[row] = rows.get(row, 0) + clicks


def total(rows, code, shards):
    """All the clicks of a code. A row that was never written counts as 0."""
    return sum(rows.get((code, i), 0) for i in range(shards))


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
        if self.asked.setdefault(key, request) != request:
            raise ValueError("this key belongs to another request")
        if key not in self.done:
            self.done[key] = await self.flights.run(key, work)
        return self.done[key]
