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
    return math.log(1 + (n - df + 0.5) / (df + 0.5))


def bm25_term(tf, dl, avgdl, k1=1.5, b=0.75):
    """How much a term seen tf times in a document of dl tokens counts: tf (k1 + 1) / (tf + k1 (1 - b + b dl / avgdl))."""
    return tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))


def bm25_search(index, query, k, k1=1.5, b=0.75):
    """The k best (chunk_id, BM25 score) rows over index["tokens"]; ties in insertion order."""
    docs = index["tokens"]
    n, avgdl = len(docs), sum(len(t) for t in docs.values()) / len(docs)
    df = document_frequency(docs.values())
    rows = []
    for cid, tokens in docs.items():
        counts = Counter(tokens)
        rows.append((cid, sum(bm25_idf(df[t], n) * bm25_term(counts[t], len(tokens), avgdl, k1, b)
                              for t in set(tokenize(query)) if counts[t])))
    rows.sort(key=lambda row: -row[1])
    return rows[:k]
