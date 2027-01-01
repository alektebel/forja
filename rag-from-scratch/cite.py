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
    # TODO: stage 25: Which sources support a claim
    raise NotImplementedError("supporting")


def unsupported(answer, context, threshold=0.6):
    """The sentences of the answer that no source supports."""
    # TODO: stage 26: Flag what nothing supports
    raise NotImplementedError("unsupported")


def bad_citations(claim, cites, context, threshold=0.6):
    """The cited ids that do not support the claim (an id not in the context never does)."""
    # TODO: stage 27: Citations that do not hold
    raise NotImplementedError("bad_citations")
