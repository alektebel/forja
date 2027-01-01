"""Citations, and the claims nothing supports.

An answer is a list of claims (sentences). A claim is supported by a source when the source
holds enough of the claim's content words. This is a lexical check, not an entailment
model: it catches an invented number or name, not a subtle misreading.

DESIGN DECISION — print an unsupported claim?
  An answer nobody can check is a liability, and it reads exactly like a correct one.
  CHOSEN: every claim is checked against the sources the model was given; a claim with no
  support is flagged, and a citation that points at a source which does not support the
  claim is flagged too.
"""

from rerank import coverage
from text import sentences, tokenize


def supporting(claim, context, threshold=0.6):
    """The ids of the (id, text) sources whose text covers at least threshold of the claim."""
    words = tokenize(claim)
    return [cid for cid, text in context if coverage(words, tokenize(text)) >= threshold]


def unsupported(answer, context, threshold=0.6):
    """The sentences of the answer that no source supports."""
    return [claim for claim in sentences(answer) if not supporting(claim, context, threshold)]


def bad_citations(claim, cites, context, threshold=0.6):
    """The cited ids that do not support the claim (an id not in the context never does)."""
    good = set(supporting(claim, context, threshold))
    return [cid for cid in cites if cid not in good]
