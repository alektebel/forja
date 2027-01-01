"""A reranker: score each (question, candidate) pair again, more carefully, and reorder.

The retriever compares a question vector with chunk vectors made before the question was
known. A reranker reads the question and one candidate together. Real systems use a
cross-encoder (a transformer over both texts); none can be downloaded here, so this one is a
deterministic stand-in with the same shape: pointwise, one score per (question, candidate).

It scores two things a bag of words cannot see:
  * coverage: the share of the question's content words found in the candidate;
  * bigram share: the share of the question's adjacent content-word pairs that are also
    adjacent in the candidate ("brake pads", "return shipping").

DESIGN DECISION — rerank how many?
  Reranking everything costs one careful score per chunk. CHOSEN: retrieve a deeper list
  (depth 20), rerank only those, keep k. It can only reorder what retrieval found.

DESIGN DECISION — judged by what?
  CHOSEN: MRR and recall@k with and without it, next to its extra work (pairs scored).
"""

from text import STOPWORDS, tokenize


def content(tokens):
    """The tokens that are not stopwords, in order. (Given.)"""
    return [t for t in tokens if t not in STOPWORDS]


def coverage(query_tokens, doc_tokens):
    """The share of the query's distinct content words that appear in doc_tokens (0.0 if none)."""
    # TODO: stage 21: How much of the question
    raise NotImplementedError("coverage")


def bigram_share(query_tokens, doc_tokens):
    """The share of the query's adjacent content-word pairs also adjacent in the doc's content words."""
    # TODO: stage 22: Words in the right order
    raise NotImplementedError("bigram_share")


def rerank_score(query, text):
    """coverage + bigram_share of the two texts' tokens."""
    # TODO: stage 23: One score per pair
    raise NotImplementedError("rerank_score")


def rerank(query, candidates, texts, k):
    """[(id, rerank_score)] for the candidate ids, best first, ties in candidate order, cut to k."""
    # TODO: stage 24: Rerank the candidates
    raise NotImplementedError("rerank")
