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
        self.values[key] = value
        self.ends.pop(key, None)
        return "OK"

    def fresh(self, key):
        """Is there a value that is still alive? A dead one is removed."""
        if key in self.ends and self.clock() >= self.ends[key]:
            del self.values[key], self.ends[key]
        return key in self.values

    def get(self, key):
        """The value, or None."""
        return self.values[key] if self.fresh(key) else None

    def delete(self, *keys):
        """Remove them. How many were there?"""
        count = 0
        for key in keys:
            if self.fresh(key):
                del self.values[key]
                self.ends.pop(key, None)
                count += 1
        return count

    def add(self, key, amount=b"1"):
        """Add to a number that is stored as text. It keeps its end. Returns the new number."""
        number = read_number(self.values[key] if self.fresh(key) else b"0") + read_number(amount)
        self.values[key] = b"%d" % number
        return number

    def expire(self, key, seconds):
        """Let it die in so many seconds. 1 if there is such a key, otherwise 0."""
        seconds = read_number(seconds)
        if not self.fresh(key):
            return 0
        self.ends[key] = self.clock() + seconds
        return 1

    def left(self, key):
        """How many seconds does it still live? -1: for ever. -2: there is none."""
        if not self.fresh(key):
            return -2
        return round(self.ends[key] - self.clock()) if key in self.ends else -1

    def sweep(self):
        """Remove all dead keys. How many were there?"""
        return sum(not self.fresh(key) for key in list(self.ends))

    def run(self, words):
        """Do what a command says, and return the answer. A mistake is an answer too: the error."""
        name = words[0].upper()
        if name not in COMMANDS:
            return ValueError("unknown command")
        least, most, work = COMMANDS[name]
        if not least <= len(words) - 1 <= most:
            return ValueError("wrong number of arguments")
        try:
            return work(self, *words[1:])
        except ValueError as error:
            return error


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
