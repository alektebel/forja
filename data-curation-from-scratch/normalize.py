"""Normalization and exact deduplication.

Two copies of one page rarely match byte for byte: a crawler sees different
case, different spacing, and full-width characters from a CJK font. Compare
the normalized text, never the raw bytes.

DESIGN DECISION — what does normalize() keep?
It folds Unicode compatibility forms (NFKC), lowercases, and collapses every
run of whitespace to one space. It keeps punctuation: "let's eat, grandma"
and "let's eat grandma" are different documents.
"""

import hashlib
import unicodedata


def normalize(text):
    """NFKC, lowercase, whitespace runs collapsed to one space, ends stripped."""
    raise NotImplementedError("stage 1")


def fingerprint(text):
    """The sha256 hex digest of the normalized text, encoded as UTF-8."""
    raise NotImplementedError("stage 2")


def exact_dedup(docs):
    """Keep the first copy of each fingerprint.

    docs is a sequence of (doc_id, text). Returns (kept, dropped): kept is the
    list of kept ids in input order, dropped maps each dropped id to the id of
    the copy that was kept.
    """
    raise NotImplementedError("stage 3")
