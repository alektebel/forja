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
    for rank, cid in enumerate(ranked_ids, start=1):
        if contains(chunks_by_id[cid], gold):
            return rank
    return None


def recall_at_k(retrieve, items, chunks_by_id, k):
    """The share of items whose answer is held by one of the first k chunks retrieve returns."""
    found = [first_hit(retrieve(item["q"], k)[:k], chunks_by_id, item["gold"]) for item in items]
    return sum(rank is not None for rank in found) / len(items)


def mean_reciprocal_rank(retrieve, items, chunks_by_id, k):
    """The mean of 1 / first_hit over the items (0 when there is no hit in the first k)."""
    total = 0.0
    for item in items:
        rank = first_hit(retrieve(item["q"], k)[:k], chunks_by_id, item["gold"])
        total += 1 / rank if rank else 0.0
    return total / len(items)


def chunking_experiment(documents, items, settings, k):
    """[{"size", "overlap", "chunks", "recall"}] per (size, overlap): chunk, index, recall@k."""
    rows = []
    for size, overlap in settings:
        chunks = [c for doc_id, text in documents.items() for c in chunk_document(doc_id, text, size, overlap)]
        index = build_index(chunks)
        retrieve = lambda q, k: [cid for cid, _ in search(index, q, k)]
        rows.append({"size": size, "overlap": overlap, "chunks": len(chunks),
                     "recall": recall_at_k(retrieve, items, {c["id"]: c for c in chunks}, k)})
    return rows
