"""Numbers for a retriever: recall@k and MRR on a labelled set of questions.

An evaluation item is {"q": question, "tenant": ..., "answer": words, "gold": span}, where
span = {"doc", "start", "end"} (docs.eval_set() makes them). retrieve(question, k) returns
a list of chunk ids, best first.

DESIGN DECISION — what is a hit?
  "The right document came back" is too kind: the chunk that came back may not hold the
  answer. CHOSEN: a retrieved chunk is a hit when it holds the whole answer span, by
  offsets. So a chunking that cuts the answer in two loses the hit, as it should.

DESIGN DECISION — recall@k, or MRR?
  recall@k asks "is it in the top k at all?" (what the model gets to read); MRR asks "how
  high?" (what a reranker improves). CHOSEN: both; the reranker is judged by MRR.

DESIGN DECISION — how to compare chunkings?
  CHOSEN: the same questions, the same TF-IDF, the same k; only size and overlap change.
  Then a change in recall is the chunking's doing.
"""

from chunks import chunk_document, contains
from index import build_index, search


def first_hit(ranked_ids, chunks_by_id, gold):
    """The rank (from 1) of the first chunk that holds the gold span, or None."""
    # TODO: stage 17: The rank of the first hit
    raise NotImplementedError("first_hit")


def recall_at_k(retrieve, items, chunks_by_id, k):
    """The share of items whose answer is held by one of the first k chunks retrieve returns."""
    # TODO: stage 18: Recall at k, end to end
    raise NotImplementedError("recall_at_k")


def mean_reciprocal_rank(retrieve, items, chunks_by_id, k):
    """The mean of 1 / first_hit over the items (0 when there is no hit in the first k)."""
    # TODO: stage 19: MRR
    raise NotImplementedError("mean_reciprocal_rank")


def chunking_experiment(documents, items, settings, k):
    """[{"size", "overlap", "chunks", "recall"}] per (size, overlap): chunk, index, recall@k."""
    # TODO: stage 20: The chunking experiment
    raise NotImplementedError("chunking_experiment")
