"""BM25, the lexical ranking that most search engines still start from (Robertson et al.).

DESIGN DECISION — which idf?
  ln((n - df + 0.5) / (df + 0.5)), the classic form, is negative for a term in more than
  half the documents: containing the word would count AGAINST a document. CHOSEN: Lucene's
  ln(1 + (n - df + 0.5) / (df + 0.5)), which is small for a common term but never negative.

DESIGN DECISION — how much does a repeated word count?
  TF-IDF dampens it with a log; BM25 saturates it: the score of a term grows with its count
  but never past (k1 + 1), and a long chunk needs more occurrences for the same score (b).
  CHOSEN: k1 = 1.5, b = 0.75, the usual values.
"""

import math
from collections import Counter

from text import document_frequency, tokenize


def bm25_idf(df, n):
    """ln(1 + (n - df + 0.5) / (df + 0.5)) for a term in df of n documents."""
    # TODO: stage 12: BM25's idf
    raise NotImplementedError("bm25_idf")


def bm25_term(tf, dl, avgdl, k1=1.5, b=0.75):
    """How much a term seen tf times in a document of dl tokens counts: tf (k1 + 1) / (tf + k1 (1 - b + b dl / avgdl))."""
    # TODO: stage 13: Saturation and length
    raise NotImplementedError("bm25_term")


def bm25_search(index, query, k, k1=1.5, b=0.75):
    """The k best (chunk_id, BM25 score) rows over index["tokens"]; ties in insertion order."""
    # TODO: stage 14: Rank with BM25
    raise NotImplementedError("bm25_search")
