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
        self.parent.setdefault(x, x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        """Merge the sets of a and b. The smaller root (by <) becomes the root."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if rb < ra:
            ra, rb = rb, ra
        self.parent[rb] = ra


def clusters(ids, pairs):
    """Every id in exactly one cluster: a sorted list of sorted lists.

    Ids that appear in no pair are clusters of one.
    """
    uf = UnionFind()
    for doc_id in ids:
        uf.find(doc_id)
    for a, b in pairs:
        uf.union(a, b)
    groups = {}
    for doc_id in ids:
        groups.setdefault(uf.find(doc_id), []).append(doc_id)
    return sorted(sorted(group) for group in groups.values())


def dedup(docs, threshold=Fraction(7, 10), num_perm=64, k=3):
    """Near-duplicate removal: shingle, sign, band, verify, cluster, keep first.

    docs is a sequence of (doc_id, text). Returns (kept, dropped): kept ids in
    input order, and dropped id -> the kept id of its cluster.
    """
    order = [doc_id for doc_id, _ in docs]
    sets = {doc_id: shingles(text, k) for doc_id, text in docs}
    perms = params(num_perm)
    sigs = {doc_id: signature({stable_hash(s) for s in sets[doc_id]}, perms)
            for doc_id in order}
    b, _ = choose_bands(num_perm, threshold)
    pairs = verify_pairs(candidates(sigs, b), sets, threshold)
    position = {doc_id: i for i, doc_id in enumerate(order)}
    kept, dropped = [], {}
    survivor = {}
    for group in clusters(order, pairs):
        first = min(group, key=position.__getitem__)
        for doc_id in group:
            survivor[doc_id] = first
    for doc_id in order:
        if survivor[doc_id] == doc_id:
            kept.append(doc_id)
        else:
            dropped[doc_id] = survivor[doc_id]
    return kept, dropped
