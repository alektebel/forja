"""
What the server knows: keys and values, and when each of them dies.

DESIGN DECISION: when does a key disappear?
  A timer for each of a million keys would be a lot of work. CHOSEN, as in Redis: nobody sees a
  dead key, because every function asks `fresh` first. And from time to time `sweep` removes those
  that nobody asks for.
"""

from messages import read_number


class Store:
    """Given: values: key -> bytes. ends: key -> the time when it dies, only for keys that die. clock() is now."""

    def __init__(self, clock):
        self.values, self.ends, self.clock = {}, {}, clock

    def set(self, key, value):
        """Remember it. A new value lives for ever, also if the old one had to die."""
        # TODO: stage 7: Remember
        raise NotImplementedError("Store.set")

    def fresh(self, key):
        """Is there a value that is still alive? A dead one is removed."""
        # TODO: stage 8: Is it still alive?
        raise NotImplementedError("Store.fresh")

    def get(self, key):
        """The value, or None."""
        # TODO: stage 9: What was it?
        raise NotImplementedError("Store.get")

    def delete(self, *keys):
        """Remove them. How many were there?"""
        # TODO: stage 10: Forget
        raise NotImplementedError("Store.delete")

    def add(self, key, amount=b"1"):
        """Add to a number that is stored as text. It keeps its end. Returns the new number."""
        # TODO: stage 11: Counting
        raise NotImplementedError("Store.add")

    def expire(self, key, seconds):
        """Let it die in so many seconds. 1 if there is such a key, otherwise 0."""
        # TODO: stage 12: You have 60 seconds
        raise NotImplementedError("Store.expire")

    def left(self, key):
        """How many seconds does it still live? -1: for ever. -2: there is none."""
        # TODO: stage 13: How much longer?
        raise NotImplementedError("Store.left")

    def sweep(self):
        """Remove all dead keys. How many were there?"""
        # TODO: stage 14: The keys that nobody asks for
        raise NotImplementedError("Store.sweep")

    def run(self, words):
        """Do what a command says, and return the answer. A mistake is an answer too: the error."""
        # TODO: stage 15: From words to an answer
        raise NotImplementedError("Store.run")


# Given: name -> (how many words must follow, how many may follow, what to do).
COMMANDS = {
    b"PING": (0, 1, lambda store, word=None: "PONG" if word is None else word),
    b"ECHO": (1, 1, lambda store, word: word),
    b"SET": (2, 2, lambda store, key, value: store.set(key, value)),
    b"GET": (1, 1, lambda store, key: store.get(key)),
    b"DEL": (1, 1000, lambda store, *keys: store.delete(*keys)),
    b"INCR": (1, 1, lambda store, key: store.add(key)),
    b"INCRBY": (2, 2, lambda store, key, amount: store.add(key, amount)),
    b"EXPIRE": (2, 2, lambda store, key, seconds: store.expire(key, seconds)),
    b"TTL": (1, 1, lambda store, key: store.left(key)),
    b"DBSIZE": (0, 0, lambda store: len(store.values)),
}
