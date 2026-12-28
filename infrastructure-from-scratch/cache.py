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
        # TODO: stage 5: Remember what was used
        raise NotImplementedError("LRU.get")

    def put(self, key, entry):
        """Store an entry as the most recently used. Drop the oldest if there are too many."""
        # TODO: stage 6: Make room
        raise NotImplementedError("LRU.put")

    def remove(self, key):
        self.entries.pop(key, None)


def cache_seconds(link, now):
    """How long an answer may be kept: 60 s, 5 s if there is no link, 600 s if it has expired."""
    # TODO: stage 7: How long is it true?
    raise NotImplementedError("cache_seconds")


def spread(seconds, r):
    """Shorten `seconds` by up to a fifth. `r` is a random number from 0 to 1."""
    # TODO: stage 8: Do not expire together
    raise NotImplementedError("spread")


async def read_through(cache, load, code, sim, rng):
    """The link for `code`: from the cache while fresh, else from `await load(code)`.

    What was loaded is stored as (link, fresh_until).
    """
    # TODO: stage 9: Look in memory first
    raise NotImplementedError("read_through")


async def change_link(cache, database, code, link):
    """Point `code` at a new link, and make the next visit load it."""
    # TODO: stage 10: Change a link
    raise NotImplementedError("change_link")


class SingleFlight:
    """Many callers want the same thing at the same time: do the work once."""

    def __init__(self, sim):
        self.sim = sim
        self.running = {}       # key -> task

    async def run(self, key, work):
        """The result of `await work()`, shared by everyone who asks while it runs."""
        # TODO: stage 11: Ask once for everybody
        raise NotImplementedError("SingleFlight.run")
