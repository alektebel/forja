"""
Copies: the web says the same thing many times, and a model learns by heart what it sees often.

DESIGN DECISION — how do you remember 1,000,000,000,000 groups of words?
  A set needs far more memory than any computer has.
  CHOSEN: a Bloom filter. It never forgets, but sometimes it thinks that it knows something new.

DESIGN DECISION — when a text is in the training data and in the test, which one goes?
  CHOSEN: always the one in the training data. Otherwise the test gets easier with each copy.
"""

import math
from hashlib import blake2b


def bloom_shape(count, error):
    """(bits, marks) for `count` things, if `error` of the unknown ones may look known.

    marks = -ln(error) / ln 2, and bits = -marks * count / ln(1 - error ** (1 / marks)), both
    rounded up.
    """
    # TODO: stage 54: How much memory?
    raise NotImplementedError("bloom_shape")


class Bloom:
    """A set that needs 10 bits for each thing, whatever its size."""

    def __init__(self, count, error=0.01):
        self.bits, self.marks = bloom_shape(count, error)
        self.memory = bytearray(self.bits)      # one byte for each bit, so it is easy to read

    def places(self, thing):
        """Provided, not an exercise: the `marks` places that belong to this thing."""
        code = blake2b(repr(thing).encode(), digest_size=16).digest()
        a, b = int.from_bytes(code[:8], "big"), int.from_bytes(code[8:], "big")
        return [(a + i * b) % self.bits for i in range(self.marks)]

    def add(self, thing):
        """Set all places of this thing to 1."""
        # TODO: stage 55: Remember it
        raise NotImplementedError("Bloom.add")

    def __contains__(self, thing):
        """`thing in bloom`: True if all its places are 1."""
        # TODO: stage 56: Have I seen it?
        raise NotImplementedError("Bloom.__contains__")


def fresh_lines(text, seen, n=13, limit=0.5):
    """The text without the lines that `seen` knows: more than `limit` of their groups of n words.

    The groups of all other lines go into `seen`. Lines with fewer than n words stay.
    """
    # TODO: stage 57: Lines that came before
    raise NotImplementedError("fresh_lines")


def drop_copies(pages, forget=True):
    """The pages without lines that came before, as new pages. Pages with nothing left are gone.

    With `forget`, each new dump starts with an empty Bloom(100_000).
    """
    # TODO: stage 58: Copies across the web
    raise NotImplementedError("drop_copies")


def sort_pieces(ids, k):
    """The starts of all pieces of k ids, with the pieces in the order of a dictionary.

    Of two equal pieces, the one further left comes first.
    """
    # TODO: stage 59: Sort the pieces
    raise NotImplementedError("sort_pieces")


def repeats(ids, k):
    """The starts of all pieces of k ids that are also further left, sorted."""
    # TODO: stage 60: Find the copies
    raise NotImplementedError("repeats")


def cut_repeats(ids, k):
    """`ids` without the pieces of k ids that were there before."""
    # TODO: stage 61: Cut them out
    raise NotImplementedError("cut_repeats")


def edits(a, b):
    """How many changes turn list a into list b? One change adds, removes or replaces one thing."""
    # TODO: stage 62: How different?
    raise NotImplementedError("edits")


def clean_split(lines, test, limit=0.9):
    """The training lines that are not nearly the same as a test line.

    Nearly the same: 1 - edits / (length of the longer one), in words, is more than `limit`.
    """
    # TODO: stage 63: Not in the test
    raise NotImplementedError("clean_split")


if __name__ == "__main__":
    from web import pages
    from clean import tidy
    found = [page._replace(text=tidy(page.text)) for page in pages() if tidy(page.text)]
    for forget in (False, True):
        kept = drop_copies(found, forget)
        print(f"{len(found)} pages. {len(kept)} are left if we forget {'after each dump' if forget else 'nothing'}")
