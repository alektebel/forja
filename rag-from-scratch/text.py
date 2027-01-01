"""Text to vectors: tokens, document frequency, TF-IDF.

A TF-IDF vector is a sparse dict {term: weight}. The weight grows with how often the term is
in the text (tf) and with how rare it is in the collection (idf).

DESIGN DECISION — TF-IDF, or a neural embedding?
  A neural embedding matches "bike" with "bicycle"; TF-IDF does not. But no model can be
  downloaded here, and an "embedding" is a weighting scheme you can write. CHOSEN: TF-IDF,
  and the limit is stated: synonyms do not match. A real model changes the numbers, not
  the shape of the pipeline.

DESIGN DECISION — which idf?
  The textbook log(n / df) is 0 for a term in every document, and other variants go
  negative, which pushes a document DOWN for containing a query word. CHOSEN: the smoothed
  idf of scikit-learn, ln((n + 1) / (df + 1)) + 1: always at least 1, largest when rare.

DESIGN DECISION — raw counts, or dampened?
  A chunk that says "chain" eight times is not eight times about chains. CHOSEN: 1 + ln(count).
  And every vector is scaled to length 1, so a dot product is a cosine.
"""

import math
import re

STOPWORDS = {"a", "an", "and", "are", "at", "be", "by", "can", "do", "does", "for", "from", "how", "i",
             "in", "is", "it", "many", "much", "my", "of", "on", "or", "should", "the", "there", "to",
             "was", "what", "when", "where", "which", "who", "with", "you", "your", "must", "long",
             "until", "get", "any"}
# Given: words too common to say what a text is about. Used by the reranker and the citations.


def sentences(text):
    """The sentences of a text. (Given.)"""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def tokenize(text):
    """The lowercase words of text: runs of letters and digits."""
    # TODO: stage 5: Words
    raise NotImplementedError("tokenize")


def document_frequency(token_lists):
    """{term: the number of token lists it appears in (once per list, however often)}."""
    # TODO: stage 6: In how many documents
    raise NotImplementedError("document_frequency")


def smooth_idf(df, n):
    """{term: ln((n + 1) / (df + 1)) + 1} for n documents."""
    # TODO: stage 7: A smoothed idf
    raise NotImplementedError("smooth_idf")


def tf_idf(tokens, idf):
    """{term: (1 + ln(count)) * idf[term]} for the terms idf knows, scaled to length 1."""
    # TODO: stage 8: A TF-IDF vector
    raise NotImplementedError("tf_idf")


def sparse_dot(a, b):
    """The dot product of two sparse vectors {term: weight}."""
    # TODO: stage 9: Dot product of sparse vectors
    raise NotImplementedError("sparse_dot")
