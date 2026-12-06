"""MinHash: a short signature whose agreement estimates Jaccard similarity.

For one random permutation of all possible shingles, the probability that two
sets have the same minimum equals their Jaccard similarity. A signature is the
minimum under each of n permutations, and the fraction of positions where two
signatures agree estimates the similarity.

DESIGN DECISION — how is a permutation made?
A universal hash (a*x + b) mod p with p = 2**61 - 1, a Mersenne prime larger
than any 64-bit shingle hash would need to be for low collision rates.
params() is provided and seeded, so every run uses the same permutations.
"""

import hashlib
from fractions import Fraction

PRIME = (1 << 61) - 1


def params(n, seed=0):
    """Provided: n deterministic (a, b) pairs, 1 <= a < PRIME, 0 <= b < PRIME."""
    out = []
    for i in range(n):
        da = hashlib.blake2b(("%d:%d:a" % (seed, i)).encode(), digest_size=8).digest()
        db = hashlib.blake2b(("%d:%d:b" % (seed, i)).encode(), digest_size=8).digest()
        out.append((int.from_bytes(da, "big") % (PRIME - 1) + 1,
                    int.from_bytes(db, "big") % PRIME))
    return out


def permute(x, a, b):
    """Where x lands under the permutation (a, b): (a*x + b) mod PRIME."""
    return (a * x + b) % PRIME


def signature(hashes, perms):
    """The minimum of each permutation over the hashes, as a tuple.

    An empty set has no minimum; its signature is PRIME in every position, so
    two empty sets agree everywhere, just as their Jaccard similarity is 1.
    """
    if not hashes:
        return tuple(PRIME for _ in perms)
    return tuple(min(permute(h, a, b) for h in hashes) for a, b in perms)


def estimate(sig_a, sig_b):
    """The fraction of positions where two signatures agree, as a Fraction."""
    if len(sig_a) != len(sig_b) or not sig_a:
        raise ValueError("signatures must be non-empty and the same length")
    return Fraction(sum(1 for x, y in zip(sig_a, sig_b) if x == y), len(sig_a))
