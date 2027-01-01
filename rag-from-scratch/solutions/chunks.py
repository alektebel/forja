"""Chunks that know where they came from.

A document is cut into chunks before it is embedded: a whole document is too long to match
one question, and too long for the prompt. Each chunk keeps its offsets in the document.

A chunk is a dict: {"id": "doc#i", "doc": doc_id, "start": s, "end": e, "text": text[s:e]}.

DESIGN DECISION — strings, or offsets?
  A chunk that cannot point back at its source cannot be cited, and an answer that cannot
  be cited cannot be checked. CHOSEN: offsets, exact: text[start:end] is the chunk's text.
  The evaluation uses them too: a chunk is relevant when it holds the whole answer span.

DESIGN DECISION — how big, and overlapping?
  Too small and a chunk loses the context that makes it match; too big and the right
  sentence is buried among others, and the prompt fills up. Overlap keeps an answer that
  sits on a boundary whole in at least one chunk. CHOSEN: measure it (evaluate.py's
  chunking_experiment), with the embedding fixed, on one labelled set of questions.
"""

import re


def sentence_spans(text):
    """(start, end) of each sentence: up to and including . ! or ?, spaces after it left out. (Given.)"""
    return [(m.start(), m.end()) for m in re.finditer(r"[^.!?\s][^.!?]*(?:[.!?]+|$)", text)]


def spans(n, size, overlap):
    """(start, end) windows of `size` over n characters; each starts size - overlap after the last."""
    if size <= 0:
        raise ValueError(f"size={size}: a chunk must hold at least one character")
    if not 0 <= overlap < size:
        raise ValueError(f"overlap={overlap} must be at least 0 and less than size={size}")
    out, start = [], 0
    while start < n:
        out.append((start, min(start + size, n)))
        if start + size >= n:
            break
        start += size - overlap
    return out


def chunk_document(doc_id, text, size, overlap):
    """The chunks of one document, with ids doc_id#0, doc_id#1, ..."""
    return [{"id": f"{doc_id}#{i}", "doc": doc_id, "start": s, "end": e, "text": text[s:e]}
            for i, (s, e) in enumerate(spans(len(text), size, overlap))]


def sentence_chunks(doc_id, text, max_chars):
    """Whole sentences, packed in order into chunks of at most max_chars (a longer sentence alone)."""
    groups = []
    for s, e in sentence_spans(text):
        if groups and e - groups[-1][0] <= max_chars:
            groups[-1][1] = e
        else:
            groups.append([s, e])
    return [{"id": f"{doc_id}#{i}", "doc": doc_id, "start": s, "end": e, "text": text[s:e]}
            for i, (s, e) in enumerate(groups)]


def contains(chunk, gold):
    """True if the chunk holds the whole gold span {"doc", "start", "end"}."""
    return chunk["doc"] == gold["doc"] and chunk["start"] <= gold["start"] and gold["end"] <= chunk["end"]
