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
    words = normalize(text).split()
    if not words:
        return set()
    if len(words) < k:
        return {tuple(words)}
    return {tuple(words[i:i + k]) for i in range(len(words) - k + 1)}


def jaccard(a, b):
    """|a ∩ b| / |a ∪ b| as an exact Fraction. Two empty sets are identical: 1."""
    if not a and not b:
        return Fraction(1)
    return Fraction(len(a & b), len(a | b))


def stable_hash(shingle):
    """A 64-bit int from blake2b over the shingle's words joined by spaces."""
    data = " ".join(shingle).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(data, digest_size=8).digest(), "big")
