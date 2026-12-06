"""Shingles, exact Jaccard, and a hash that does not change between runs.

DESIGN DECISION — why not Python's hash()?
hash() of a str is salted per process (PYTHONHASHSEED). A MinHash signature
built with it changes on every restart, so yesterday's index cannot be
compared with today's documents. stable_hash() uses blake2b, which is the
same everywhere.
"""

import hashlib
from fractions import Fraction

from normalize import normalize


def shingles(text, k=3):
    """The set of k-word tuples of the normalized text.

    An empty text has no shingles. A text shorter than k words is one shingle:
    the whole text.
    """
    raise NotImplementedError("stage 4")


def jaccard(a, b):
    """|a ∩ b| / |a ∪ b| as an exact Fraction. Two empty sets are identical: 1."""
    raise NotImplementedError("stage 5")


def stable_hash(shingle):
    """A 64-bit int from blake2b over the shingle's words joined by spaces."""
    raise NotImplementedError("stage 6")
