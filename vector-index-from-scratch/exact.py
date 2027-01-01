"""The exact answer, and the number that says how far from it you are.

Brute force: score the query against every stored vector and keep the k best. It does
not scale, and that is not its job. Its job is to be right, so that every faster index
later in the course has something to be measured against.

DESIGN DECISION — what is the gold for an approximate index?
  A hand-labelled set only speaks about what a person thought to label, and the
  approximate answer cannot be its own gold. CHOSEN: the exact top-k for the same query.
  recall@k then says how much of the true answer a faster index kept.

DESIGN DECISION — recall divided by what?
  By k, a query with 2 relevant documents can never score above 2/k, and one with 20
  can never be complete. CHOSEN: divided by the number of relevant documents.

DESIGN DECISION — cosine on every comparison, or unit vectors once?
  Cosine divides by two norms per comparison: a square root per stored vector, per
  query. CHOSEN: normalize each vector once when it is stored; then the dot product of
  two unit vectors is their cosine, and a search costs one dot product per vector.

DESIGN DECISION — how are ties broken?
  If equal scores come back in any order, the same query ranks differently between runs
  and every recall number measures noise. CHOSEN: equal scores keep insertion order.
"""

import math


def dot(a, b):
    """The dot product of two vectors of the same length."""
    # TODO: stage 1: Score two vectors
    raise NotImplementedError("dot")


def normalize(v):
    """v scaled to length 1, as a tuple; a zero vector stays all zeros."""
    # TODO: stage 2: Unit vectors, once
    raise NotImplementedError("normalize")


def scan(query, vectors, k, score):
    """The k best (key, score) rows of {key: vector}, best first; ties in insertion order."""
    # TODO: stage 3: The exact top k
    raise NotImplementedError("scan")


def recall_at_k(relevant, retrieved, k):
    """The share of the relevant keys found in the first k retrieved keys."""
    # TODO: stage 4: Recall at k
    raise NotImplementedError("recall_at_k")


def mean_recall(search, queries, gold, k):
    """The mean recall@k of search(query, k) over the queries; gold[i] lists query i's keys."""
    # TODO: stage 5: Recall over many queries
    raise NotImplementedError("mean_recall")


def exact_gold(vectors, queries, k, score):
    """For each query, the keys of the exact top k: the gold for an approximate index."""
    # TODO: stage 6: The gold is the exact answer
    raise NotImplementedError("exact_gold")


if __name__ == "__main__":
    import world
    vectors = {k: normalize(v) for k, v in world.corpus(500, 16, 10, seed=1).items()}
    qs = world.queries(20, 16, 10, seed=1)
    gold = exact_gold(vectors, qs, 10, dot)
    exact = lambda q, k: scan(q, vectors, k, dot)
    print("exact scan against its own gold: recall@10 =", mean_recall(exact, qs, gold, 10))
