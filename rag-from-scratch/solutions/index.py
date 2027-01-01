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
    tokens = {c["id"]: tokenize(c["text"]) for c in chunks}
    idf = smooth_idf(document_frequency(tokens.values()), len(chunks))
    return {"idf": idf, "tokens": tokens, "vectors": {cid: tf_idf(t, idf) for cid, t in tokens.items()}}


def search(index, query, k):
    """The k best (chunk_id, cosine) rows for the query text; ties in insertion order."""
    q = tf_idf(tokenize(query), index["idf"])
    rows = [(cid, sparse_dot(q, v)) for cid, v in index["vectors"].items()]
    rows.sort(key=lambda row: -row[1])
    return rows[:k]
