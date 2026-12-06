"""From duplicate pairs to clusters, and one survivor per cluster.

Pairs are not enough: if a~b and b~c, then a, b and c are one cluster even when
a and c were never compared. Union-find merges them in near-linear time.

DESIGN DECISION — which copy survives?
The one that appears first in the input. The input order is the crawl order,
and the earliest copy is usually the original. It is also deterministic.
"""

from fractions import Fraction

from lsh import candidates, choose_bands, verify_pairs
from minhash import params, signature
from shingles import shingles, stable_hash


class UnionFind:
    """Disjoint sets over hashable ids."""

    def __init__(self):
        self.parent = {}

    def find(self, x):
        """The root of x's set. An unseen id is its own set. Compresses paths."""
        raise NotImplementedError("stage 15")

    def union(self, a, b):
        """Merge the sets of a and b. The smaller root (by <) becomes the root."""
        raise NotImplementedError("stage 15")


def clusters(ids, pairs):
    """Every id in exactly one cluster: a sorted list of sorted lists.

    Ids that appear in no pair are clusters of one.
    """
    raise NotImplementedError("stage 16")


def dedup(docs, threshold=Fraction(7, 10), num_perm=64, k=3):
    """Near-duplicate removal: shingle, sign, band, verify, cluster, keep first.

    docs is a sequence of (doc_id, text). Returns (kept, dropped): kept ids in
    input order, and dropped id -> the kept id of its cluster.
    """
    raise NotImplementedError("stage 17")
