"""The exact index: every chunk as a TF-IDF vector, and a brute-force search over them.

An index is a dict {"idf": {...}, "vectors": {chunk_id: vector}, "tokens": {chunk_id: tokens}}.

DESIGN DECISION — brute force, or an approximate index?
  An approximate index is measured against the exact answer (vector-index-from-scratch is
  that course). With a few hundred chunks, a scan is fast. CHOSEN: brute force; it is the
  baseline every retriever below is compared with.

DESIGN DECISION — what breaks a tie?
  CHOSEN: the order the chunks were added, so the same question ranks the same way every
  run, and a recall number measures the retriever, not the dict order.
"""

from text import document_frequency, smooth_idf, sparse_dot, tf_idf, tokenize


def build_index(chunks):
    """{"idf", "vectors", "tokens"} for a list of chunks: idf from the chunks' own tokens."""
    # TODO: stage 10: Index the chunks
    raise NotImplementedError("build_index")


def search(index, query, k):
    """The k best (chunk_id, cosine) rows for the query text; ties in insertion order."""
    # TODO: stage 11: Search the index
    raise NotImplementedError("search")
