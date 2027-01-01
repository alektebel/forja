"""Hybrid retrieval: fuse two rankings by rank, not by score (Cormack et al., 2009).

DESIGN DECISION — add the scores?
  A cosine lies in [0, 1]; a BM25 score can be 12. Added, BM25 decides everything, and a
  change of k1 changes the fusion. CHOSEN: reciprocal rank fusion: each list gives a
  document 1 / (c + rank), and the sums are ranked. Only the ranks are used, so the two
  scales never meet. c = 60, as in the paper, keeps one first place from dominating.
"""

from bm25 import bm25_search
from index import search


def rrf(rankings, c=60):
    """[(id, sum of 1 / (c + rank))] over lists of ids, best first; ranks start at 1; ties by first appearance."""
    # TODO: stage 15: Reciprocal rank fusion
    raise NotImplementedError("rrf")


def hybrid_search(index, query, k, depth=20):
    """rrf of the ids of search and bm25_search (each to depth), cut to k."""
    # TODO: stage 16: Hybrid search
    raise NotImplementedError("hybrid_search")
