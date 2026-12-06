"""Locality-sensitive hashing: compare only the pairs that might be duplicates.

Comparing every pair of a billion documents is impossible. Cut each signature
into b bands of r rows; two documents become a candidate pair when any band
matches exactly. The chance of that is 1 - (1 - s**r)**b for similarity s: an
S-curve whose steep part sits near the threshold you choose.

DESIGN DECISION — why verify candidates?
LSH trades exactness for speed. Some candidates fall below the threshold
(false positives), so every candidate is checked with exact Jaccard before
anything is removed. False negatives are the price you accept.
"""

from fractions import Fraction

from shingles import jaccard


def bands(sig, b):
    """Split a signature into b tuples of r = len(sig) // b rows each.

    Raises ValueError when b does not divide the signature length.
    """
    raise NotImplementedError("stage 10")


def candidates(signatures, b):
    """Sorted list of (id_a, id_b) pairs, id_a < id_b, sharing at least one band.

    signatures maps doc id -> signature. A bucket is keyed by (band index,
    band), so equal rows in different band positions do not collide.
    """
    raise NotImplementedError("stage 11")


def collision_probability(s, b, r):
    """1 - (1 - s**r)**b, exactly, for a Fraction similarity s."""
    raise NotImplementedError("stage 12")


def choose_bands(n, threshold):
    """(b, r) with b * r == n whose collision probability at threshold is nearest 1/2.

    Ties go to the smaller b.
    """
    raise NotImplementedError("stage 13")


def verify_pairs(pairs, shingle_sets, threshold):
    """The pairs whose exact Jaccard is at least threshold, in input order."""
    raise NotImplementedError("stage 14")
