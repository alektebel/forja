"""When an answer is wrong, find the first layer that lost it.

A question goes through four layers: the collection (is the answer in some chunk?), the
retriever (did a retrieved chunk hold it?), the reranker and the budget (was that chunk in
what the model was shown?), and the model (did the answer use it?).

DESIGN DECISION — fix the prompt first?
  A wrong answer invites prompt changes. If the answer never reached the context, no prompt
  can fix it. CHOSEN: check the layers in order, and blame the first one that lost the
  answer.
"""

from chunks import contains
from evaluate import first_hit

LAYERS = ("not in collection", "not retrieved", "dropped by reranker", "not used by the model", "ok")


def answer_matches(answer, expected):
    """True if the expected words appear in the answer, ignoring case and runs of spaces."""
    return " ".join(expected.lower().split()) in " ".join(answer.lower().split())


def diagnose(item, chunks_by_id, retrieved, shown, answer):
    """The first of LAYERS that lost the answer of item, or "ok"."""
    if not any(contains(c, item["gold"]) for c in chunks_by_id.values()):
        return "not in collection"
    if first_hit(retrieved, chunks_by_id, item["gold"]) is None:
        return "not retrieved"
    if first_hit(shown, chunks_by_id, item["gold"]) is None:
        return "dropped by reranker"
    if not answer_matches(answer, item["answer"]):
        return "not used by the model"
    return "ok"


def tally(diagnoses):
    """{layer: count} for every layer of LAYERS, in that order, zeros included."""
    return {layer: diagnoses.count(layer) for layer in LAYERS}
