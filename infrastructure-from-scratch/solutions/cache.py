"""
A cache: keep recent answers in memory, so the database is asked less.

An entry is a pair (link, fresh_until). The link is None when the code does not exist.

DESIGN DECISION — what happens to an entry that is no longer fresh?
  Deleting it frees memory at once.
  CHOSEN: keep it until its place is needed. When the database is down, an old answer is
  better than none (stage `read_or_stale`).
"""


class LRU:
    """At most `size` entries. When full, the one unused for longest leaves."""

    def __init__(self, size):
        self.size = size
        self.entries = {}       # a dict remembers the order in which keys were added

    def get(self, key):
        """The entry, or None. An entry that is read becomes the most recently used."""
        if key not in self.entries:
            return None
        entry = self.entries.pop(key)
        self.entries[key] = entry
        return entry

    def put(self, key, entry):
        """Store an entry as the most recently used. Drop the oldest if there are too many."""
        self.entries.pop(key, None)
        self.entries[key] = entry
        if len(self.entries) > self.size:
            del self.entries[next(iter(self.entries))]

    def remove(self, key):
        self.entries.pop(key, None)


def cache_seconds(link, now):
    """How long an answer may be kept: 60 s, 5 s if there is no link, 600 s if it has expired."""
    if link is None:
        return 5.0
    if link.expires is not None and now >= link.expires:
        return 600.0
    return 60.0


def spread(seconds, r):
    """Shorten `seconds` by up to a fifth. `r` is a random number from 0 to 1."""
    return seconds * (1 - 0.2 * r)


async def read_through(cache, load, code, sim, rng):
    """The link for `code`: from the cache while fresh, else from `await load(code)`.

    What was loaded is stored as (link, fresh_until).
    """
    entry = cache.get(code)
    if entry is not None and sim.now < entry[1]:
        return entry[0]
    link = await load(code)
    cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
    return link


async def change_link(cache, database, code, link):
    """Point `code` at a new link, and make the next visit load it."""
    await database.write(code, link)
    cache.remove(code)


class SingleFlight:
    """Many callers want the same thing at the same time: do the work once."""

    def __init__(self, sim):
        self.sim = sim
        self.running = {}       # key -> task

    async def run(self, key, work):
        """The result of `await work()`, shared by everyone who asks while it runs."""
        if key in self.running:
            return await self.running[key]
        self.running[key] = self.sim.start(work())
        try:
            return await self.running[key]
        finally:
            del self.running[key]
