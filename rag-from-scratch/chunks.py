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
    # TODO: stage 1: Windows over a text
    raise NotImplementedError("spans")


def chunk_document(doc_id, text, size, overlap):
    """The chunks of one document, with ids doc_id#0, doc_id#1, ..."""
    # TODO: stage 2: Chunks that point back
    raise NotImplementedError("chunk_document")


def sentence_chunks(doc_id, text, max_chars):
    """Whole sentences, packed in order into chunks of at most max_chars (a longer sentence alone)."""
    # TODO: stage 3: Chunks of whole sentences
    raise NotImplementedError("sentence_chunks")


def contains(chunk, gold):
    """True if the chunk holds the whole gold span {"doc", "start", "end"}."""
    # TODO: stage 4: Does this chunk hold the answer?
    raise NotImplementedError("contains")
