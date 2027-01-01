# RAG From Scratch

Build a retrieval-augmented generation stack from the parts up, in pure standard-library
Python, and measure what each part does: chunking, TF-IDF, BM25, fusion, a reranker,
citations, tenant isolation, generation, and a diagnosis that names the layer where a wrong
answer got lost.

RAG is usually drawn as *embed, store, retrieve, generate*. The diagram hides every decision
that matters. Here each one is a function you write and a number you see.

Each stage asks for **one function**, usually a few lines. `python3 rag.py` runs as much of
the pipeline as you have written.

## How to work

```bash
python3 check.py      # grade up to the first stage that is not done
python3 check.py 14   # grade one stage
python3 rag.py        # run the pipeline over the shop documents
```

The page for each stage is in `stages/`. Given, not exercises: `docs.py` (14 documents of two
tenants, a bicycle shop and a bakery, and 39 labelled questions with the exact span that
answers each), `llm.py` (a deterministic fake model) and `rag.py` (the experiment).

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-4 | `chunks.py` | Fixed windows with overlap, sentence packing, offsets back into the document |
| 5-9 | `text.py` | Tokens, document frequency, a smoothed idf, TF-IDF vectors, sparse dot product |
| 10-11 | `index.py` | The exact index and brute-force search: the baseline |
| 12-14 | `bm25.py` | BM25 with saturation and length normalisation |
| 15-16 | `fuse.py` | Reciprocal rank fusion and hybrid search |
| 17-20 | `evaluate.py` | First hit, recall@k, MRR, the chunking experiment |
| 21-24 | `rerank.py` | A pointwise reranker (coverage + word order) |
| 25-27 | `cite.py` | Supporting sources, unsupported claims, bad citations |
| 28-29 | `tenant.py` | One table per tenant; a search that cannot cross |
| 30-32 | `generate.py` | A context budget, a prompt with source ids, one answer |
| 33-35 | `diagnose.py` | Right answer?, the first layer that lost it, the tally |

## Design decisions

- **Chunks keep their offsets.** `text[start:end]` is exactly the chunk, so a citation points
  at the bytes the model read, and the evaluation can ask "does this chunk hold the answer
  span?" instead of "does it look relevant?".
- **The labels are spans, not documents.** A chunk is a hit only if it holds the whole answer.
  That is what makes the chunking experiment honest: a window that cuts the answer in two is a
  miss, as it is for the model.
- **A smoothed idf.** `ln((n+1)/(df+1)) + 1` is never negative and never zero: a word in every
  chunk weighs 1, not less than a word nobody uses. BM25 uses the Lucene form
  `ln(1 + (n-df+.5)/(df+.5))` for the same reason.
- **Fuse ranks, not scores.** A cosine lives in [0, 1]; a BM25 score is 12. Added, BM25 decides
  everything. Reciprocal rank fusion uses only positions.
- **Retrieve deep, rerank few.** The reranker scores each (question, chunk) pair on its own
  (pointwise) and only reorders what retrieval found: it can move an answer from rank 8 to rank
  1, never find one at rank 25. MRR shows the moves recall@k cannot.
- **Tenant isolation made unrepresentable.** The store is `{tenant: {chunk_id: vector}}` and
  `tenant_search` needs a tenant and reads one table. There is no argument to forget. An
  embedding is the document lightly encoded; a vector from the wrong tenant is a leaked
  document.
- **Generation last, with ids.** The prompt names every source `[id] text`, so the answer can
  cite, the citation can be checked, and a wrong answer can be traced.
- **Diagnose in order.** not in collection → not retrieved → dropped by the reranker (or the
  budget) → not used by the model. A wrong answer whose chunk never reached the prompt is a
  retrieval bug; rewording the prompt cannot fix it.

## Measured

`python3 rag.py` on the solutions (39 questions, 38 answerable; k = 3):

**Chunking**, the TF-IDF index fixed, only the chunks change. *chars read* is what the model
would read for 3 chunks.

| size | overlap | chunks | recall@3 | chars read |
|---|---|---|---|---|
| 80 | 0 | 79 | 0.395 | 218 |
| 80 | 40 | 135 | 0.684 | 235 |
| 160 | 0 | 43 | 0.605 | 400 |
| 160 | 80 | 65 | 0.842 | 453 |
| 300 | 0 | 27 | 0.816 | 637 |
| 300 | 100 | 27 | 0.895 | 781 |
| 600 | 0 | 14 | 0.947 | 1228 |
| sentences, ≤ 200 | — | 38 | 0.842 | 451 |

Overlap buys recall at every size (answers cut in two come back whole in the next window).
Bigger chunks win recall on a 14-document corpus, where one chunk is nearly a document; they
pay in what the model must read. Sentence packing matches 160/80 with fewer, whole chunks.

**Retrievers**, sentence chunks:

| retriever | recall@1 | recall@3 | MRR@3 | ms/query |
|---|---|---|---|---|
| TF-IDF (exact) | 0.711 | 0.842 | 0.768 | 0.03 |
| BM25 | 0.711 | 0.842 | 0.768 | 0.37 |
| hybrid (RRF of the top 10 of each) | 0.711 | 0.842 | 0.768 | 0.30 |
| hybrid + reranker (10 pairs) | 0.711 | 0.974 | 0.829 | 0.42 |

BM25 and hybrid reorder 14 of the questions but land on the same totals: on a small corpus
of short, similar chunks the two lexical retrievers agree where it counts. Do not read this as
"fusion never helps": it helps when the retrievers fail differently (a dense embedding and
BM25 do; two lexical ones mostly do not). The reranker helps here because it sees word order.

**Tenants**: with one shared index, 19 of the 117 chunks in the top 3 belonged to the other
tenant. Through `tenant_search`: 0.

**Diagnosis** of the end-to-end answers (one index per tenant, reranked, 600-character
context, FakeLLM reading the first 3 sources):

| not in collection | not retrieved | dropped by reranker | not used by the model | ok |
|---|---|---|---|---|
| 1 | 0 | 1 | 6 | 31 |

"not in collection" is the question about the archived document: the model still answered it
from a nearby chunk, and the citation check passes because the sentence really is in that
source. A citation check proves the words came from the context, not that they answer the
question.

## Where this stops

- **No neural embeddings.** TF-IDF and BM25 only, so nothing is downloaded. They do not match
  synonyms ("bike" and "bicycle" are different words); that gap is why dense embeddings exist.
  A real model changes the vectors, not the shape of the pipeline.
- **The reranker is a stand-in.** A cross-encoder runs a transformer over the question and the
  chunk together. Ours adds word coverage and adjacent-pair overlap. Same interface, same
  place in the pipeline, much weaker judgement.
- **The model is a stand-in.** `FakeLLM` is deterministic: it returns the source sentence that
  shares the most content words with the question, among the first 3 sources, and cites it.
  It never invents, so "not used by the model" here means it picked the wrong sentence or
  found none.
- **The citation check is lexical.** It catches an invented number or an unsupported sentence,
  not a subtle misreading.
- **Small corpus, exact search.** 14 documents need no approximate index; the
  `vector-index-from-scratch` course builds those and measures what they give up.
- **In memory.** No persistence and no updates after indexing.
