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
    if b <= 0 or len(sig) % b:
        raise ValueError("b=%r does not divide a signature of %d rows" % (b, len(sig)))
    r = len(sig) // b
    return [tuple(sig[i * r:(i + 1) * r]) for i in range(b)]


def candidates(signatures, b):
    """Sorted list of (id_a, id_b) pairs, id_a < id_b, sharing at least one band.

    signatures maps doc id -> signature. A bucket is keyed by (band index,
    band), so equal rows in different band positions do not collide.
    """
    buckets = {}
    for doc_id in sorted(signatures):
        for index, band in enumerate(bands(signatures[doc_id], b)):
            buckets.setdefault((index, band), []).append(doc_id)
    pairs = set()
    for ids in buckets.values():
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                pairs.add((ids[i], ids[j]))
    return sorted(pairs)


def collision_probability(s, b, r):
    """1 - (1 - s**r)**b, exactly, for a Fraction similarity s."""
    s = Fraction(s)
    return 1 - (1 - s ** r) ** b


def choose_bands(n, threshold):
    """(b, r) with b * r == n whose collision probability at threshold is nearest 1/2.

    Ties go to the smaller b.
    """
    best = None
    for b in range(1, n + 1):
        if n % b:
            continue
        r = n // b
        gap = abs(collision_probability(threshold, b, r) - Fraction(1, 2))
        if best is None or gap < best[0]:
            best = (gap, b, r)
    return best[1], best[2]


def verify_pairs(pairs, shingle_sets, threshold):
    """The pairs whose exact Jaccard is at least threshold, in input order."""
    return [(a, b) for a, b in pairs
            if jaccard(shingle_sets[a], shingle_sets[b]) >= threshold]
