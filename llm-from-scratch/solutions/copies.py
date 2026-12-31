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
    marks = math.ceil(-math.log(error) / math.log(2))
    return math.ceil(-marks * count / math.log(1 - error ** (1 / marks))), marks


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
        for place in self.places(thing):
            self.memory[place] = 1

    def __contains__(self, thing):
        """`thing in bloom`: True if all its places are 1."""
        return all(self.memory[place] for place in self.places(thing))


def fresh_lines(text, seen, n=13, limit=0.5):
    """The text without the lines that `seen` knows: more than `limit` of their groups of n words.

    The groups of all other lines go into `seen`. Lines with fewer than n words stay.
    """
    kept = []
    for line in text.split("\n"):
        words = line.split()
        groups = [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]
        if groups and sum(group in seen for group in groups) / len(groups) > limit:
            continue
        for group in groups:
            seen.add(group)
        kept.append(line)
    return "\n".join(kept)


def drop_copies(pages, forget=True):
    """The pages without lines that came before, as new pages. Pages with nothing left are gone.

    With `forget`, each new dump starts with an empty Bloom(100_000).
    """
    kept, dump, seen = [], None, Bloom(100_000)
    for page in pages:
        if forget and page.dump != dump:
            dump, seen = page.dump, Bloom(100_000)
        text = fresh_lines(page.text, seen)
        if text:
            kept.append(page._replace(text=text))
    return kept


def sort_pieces(ids, k):
    """The starts of all pieces of k ids, with the pieces in the order of a dictionary.

    Of two equal pieces, the one further left comes first.
    """
    return sorted(range(len(ids) - k + 1), key=lambda i: ids[i:i + k])


def repeats(ids, k):
    """The starts of all pieces of k ids that are also further left, sorted."""
    order = sort_pieces(ids, k)
    return sorted(b for a, b in zip(order, order[1:]) if ids[a:a + k] == ids[b:b + k])


def cut_repeats(ids, k):
    """`ids` without the pieces of k ids that were there before."""
    gone = {i + j for i in repeats(ids, k) for j in range(k)}
    return [x for i, x in enumerate(ids) if i not in gone]


def edits(a, b):
    """How many changes turn list a into list b? One change adds, removes or replaces one thing."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        old, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(old[j] + 1, row[-1] + 1, old[j - 1] + (x != y)))
    return row[-1]


def clean_split(lines, test, limit=0.9):
    """The training lines that are not nearly the same as a test line.

    Nearly the same: 1 - edits / (length of the longer one), in words, is more than `limit`.
    """
    test = [line.split() for line in test]

    def alike(a, b):
        return 1 - edits(a, b) / max(len(a), len(b), 1) > limit
    return [line for line in lines if not any(alike(line.split(), other) for other in test)]


if __name__ == "__main__":
    from web import pages
    from clean import tidy
    found = [page._replace(text=tidy(page.text)) for page in pages() if tidy(page.text)]
    for forget in (False, True):
        kept = drop_copies(found, forget)
        print(f"{len(found)} pages. {len(kept)} are left if we forget {'after each dump' if forget else 'nothing'}")
