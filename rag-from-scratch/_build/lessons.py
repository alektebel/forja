"""Writes ../lessons.json. Edit the rows here, then: python3 _build/lessons.py

A row: (file, target, title, tags, context, task, example, predict, hint 1, hint 2).
"""

import json
import pathlib

ROWS = [
    # --- chunks.py
    ("chunks.py", "spans", "Windows over a text", ["chunks"],
     "A document is cut into chunks before it is indexed: a whole document is too long to match one question. "
     "First the windows: where each chunk starts and ends.",
     "Return (start, end) pairs over n characters: windows of size, each starting size - overlap after the last, "
     "the last cut at n, none after the window that reaches n. size <= 0, or overlap not in 0..size-1: ValueError.",
     ">>> spans(7, 3, 1)\n[(0, 3), (2, 5), (4, 7)]",
     "spans(10, 4, 2): how many windows, and which is the last?",
     "Stop as soon as a window reaches n.",
     "overlap = size would never move forward: that is why it is refused."),
    ("chunks.py", "chunk_document", "Chunks that point back", ["chunks"],
     "A chunk that cannot point back at its source cannot be cited. Each chunk keeps its document and its "
     "offsets, so text[start:end] is exactly its text.",
     "Return one dict per window of spans(len(text), size, overlap): {'id': doc_id + '#' + its number from 0, "
     "'doc': doc_id, 'start', 'end', 'text': text[start:end]}.",
     ">>> [c['id'] for c in chunk_document('faq', 'abcdefgh', 5, 0)]\n['faq#0', 'faq#1']",
     "Why must the text not be stripped of its spaces?",
     "enumerate gives the number with each window.",
     "The offsets are the window's, unchanged."),
    ("chunks.py", "sentence_chunks", "Chunks of whole sentences", ["chunks"],
     "Fixed windows cut sentences, and answers, in two. Packing whole sentences keeps them whole. "
     "sentence_spans(text) is given: the (start, end) of each sentence.",
     "Go through the sentence spans in order. Add a sentence to the current chunk if the chunk would then span "
     "at most max_chars (from its start to the sentence's end); else start a new chunk. Return dicts as in "
     "chunk_document.",
     ">>> [c['text'] for c in sentence_chunks('d', 'One. Two. Three three.', 10)]\n['One. Two.', 'Three three.']",
     "A sentence of 300 characters and max_chars 200: what happens to it?",
     "Keep each group as [start, end] and stretch its end.",
     "The span counts the spaces between sentences too."),
    ("chunks.py", "contains", "Does this chunk hold the answer?", ["chunks", "eval"],
     "The evaluation set gives each question's answer as a span {'doc', 'start', 'end'} in a document. A "
     "chunk helps only if it holds the whole answer.",
     "Return True if chunk is from gold's document and its start <= gold's start and gold's end <= its end.",
     ">>> contains({'doc': 'd', 'start': 0, 'end': 9}, {'doc': 'd', 'start': 4, 'end': 9})\nTrue",
     "A chunk holds the first half of the answer. Is it a hit?",
     "Three comparisons joined by and.",
     "Equal edges count as inside."),
    # --- text.py
    ("text.py", "tokenize", "Words", ["text"],
     "Before text can be weighted it is split into words. The same rule must be used for chunks and questions, "
     "or 'Chain?' never meets 'chain'.",
     "Return the lowercase runs of letters and digits of text, in order.",
     ">>> tokenize('Brakes: 2 years!')\n['brakes', '2', 'years']",
     "What does tokenize('e-bike') give?",
     "re.findall with a character class.",
     "Lowercase first."),
    ("text.py", "document_frequency", "In how many documents", ["text"],
     "A word in every chunk says nothing about any of them; a rare word says a lot. The first count is in how "
     "many documents each word appears.",
     "Return {term: the number of token lists that contain it}. A term repeated in one list counts once.",
     ">>> document_frequency([['a', 'a'], ['a', 'b']])\n{'a': 2, 'b': 1}",
     "'chain' appears 8 times in one chunk and nowhere else. Its document frequency?",
     "set() removes the repeats of one list.",
     "dict.get with a default of 0."),
    ("text.py", "smooth_idf", "A smoothed idf", ["text"],
     "Inverse document frequency weights rare words up. log(n / df) is 0 for a word in every document, and some "
     "variants go negative: containing the word would push a chunk down.",
     "Return {term: ln((n + 1) / (df + 1)) + 1} for each term of df, n being the number of documents.",
     ">>> round(smooth_idf({'x': 1}, 1)['x'], 3)\n1.0",
     "n = 9: which is larger, the idf of a term in 1 document or in 9?",
     "math.log is the natural log.",
     "The + 1 inside the log keeps it finite; the + 1 outside keeps it at least 1."),
    ("text.py", "tf_idf", "A TF-IDF vector", ["text"],
     "A chunk becomes a sparse vector {term: weight}. Repeats count, but dampened: saying 'chain' eight times does "
     "not make a chunk eight times about chains.",
     "Count the tokens that idf knows. Weight each (1 + ln(count)) * idf[term]. Scale the vector to length 1 "
     "(leave an empty one empty). Return the dict.",
     ">>> tf_idf(['x', 'x', 'y'], {'x': 1.0})\n{'x': 1.0}",
     "Why scale every vector to length 1?",
     "Terms unknown to idf are left out, not given weight 0.",
     "The length is the square root of the sum of squares."),
    ("text.py", "sparse_dot", "Dot product of sparse vectors", ["text"],
     "Sparse vectors store only their non-zero terms. Their dot product is a sum over the terms they share; for "
     "unit vectors it is the cosine.",
     "Return the sum of a[t] * b[t] over the terms t in both.",
     ">>> sparse_dot({'x': 0.5, 'y': 1.0}, {'y': 2.0})\n2.0",
     "One vector has 3 terms, the other 3,000. Which should you loop over?",
     "dict.get(t, 0.0) for a missing term.",
     "Loop over the smaller one."),
    # --- index.py
    ("index.py", "build_index", "Index the chunks", ["index"],
     "The exact index: every chunk as a TF-IDF vector, with the idf learned from the chunks themselves.",
     "Return {'tokens': {id: tokenize(text)}, 'idf': smooth_idf(document_frequency of those token lists, the "
     "number of chunks), 'vectors': {id: tf_idf(its tokens, idf)}}, in chunk order.",
     ">>> sorted(build_index([{'id': 'a#0', 'text': 'Hi there'}])['tokens']['a#0'])\n['hi', 'there']",
     "Is n the number of chunks or the number of documents, and does it matter?",
     "Tokenize once, use it twice.",
     "Dict comprehensions keep the chunks' order."),
    ("index.py", "search", "Search the index", ["index"],
     "Brute force: the question becomes a vector with the same idf, and every chunk is scored against it. It is "
     "the baseline every other retriever is compared with.",
     "Make the query's tf_idf(tokenize(query), index['idf']). Return the k best (id, sparse_dot) rows, best first; "
     "equal scores keep insertion order.",
     ">>> index = build_index([{'id': 'a#0', 'text': 'frames'}, {'id': 'b#0', 'text': 'chains'}])\n"
     ">>> [cid for cid, _ in search(index, 'Chains!', 1)]\n['b#0']",
     "A question whose words are in no chunk: what comes back?",
     "Python's sort is stable.",
     "Sort on the score alone, descending."),
    # --- bm25.py
    ("bm25.py", "bm25_idf", "BM25's idf", ["bm25"],
     "BM25 ranks by words too, with its own idf. The classic ln((n - df + 0.5) / (df + 0.5)) is negative for a "
     "word in most documents.",
     "Return ln(1 + (n - df + 0.5) / (df + 0.5)), the form Lucene uses.",
     ">>> round(bm25_idf(5, 10), 3)\n0.693",
     "A term in all 10 of 10 documents: the classic idf, and this one?",
     "math.log.",
     "The 1 + inside the log keeps it above 0."),
    ("bm25.py", "bm25_term", "Saturation and length", ["bm25"],
     "In BM25 a repeated word counts more, but never past a ceiling, and a long chunk needs more repeats for the "
     "same score.",
     "Return tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl)), with k1 = 1.5 and b = 0.75 by default.",
     ">>> bm25_term(2, 5, 10, k1=1.0, b=1.0)\n1.6",
     "tf = 1,000 in an average chunk: about how much, at most?",
     "One expression.",
     "b = 0 turns the length off."),
    ("bm25.py", "bm25_search", "Rank with BM25", ["bm25"],
     "Now the ranking: each chunk scores the sum, over the question's words, of idf times the term score.",
     "Over index['tokens']: n, avgdl, document_frequency. For each chunk, sum bm25_idf * bm25_term over each "
     "distinct query word it contains (k1, b passed on). Return the k best (id, score), best first, ties in order.",
     ">>> index = build_index([{'id': 'a', 'text': 'chain chain'}, {'id': 'b', 'text': 'frame'}])\n"
     ">>> bm25_search(index, 'chain', 2)[0][0]\n'a'",
     "The question says 'chain chain'. Does chain count twice?",
     "collections.Counter gives tf for every word at once.",
     "set(tokenize(query)): each query word once."),
    # --- fuse.py
    ("fuse.py", "rrf", "Reciprocal rank fusion", ["fuse"],
     "Two retrievers, two scales: a cosine below 1, a BM25 score of 12. Added, BM25 decides everything. Fusing "
     "by rank ignores the scales.",
     "Each list gives each id 1 / (c + rank), ranks from 1. Return [(id, summed score)], best first; ties keep "
     "the order ids were first met, list by list.",
     ">>> rrf([['a', 'b'], ['b']], c=0)\n[('b', 1.5), ('a', 1.0)]",
     "An id first in one list and absent from the other, or third in both: which wins with c = 60?",
     "enumerate(ranking, start=1).",
     "A dict keeps first-met order; a stable sort keeps it for ties."),
    ("fuse.py", "hybrid_search", "Hybrid search", ["fuse"],
     "Hybrid retrieval: the TF-IDF ranking and the BM25 ranking, each to some depth, fused by rank.",
     "Take the ids of search(index, query, depth) and of bm25_search(index, query, depth); return the first k rows "
     "of rrf of the two lists, in that order.",
     ">>> index = build_index([{'id': 'a', 'text': 'chain'}, {'id': 'b', 'text': 'frame'}])\n"
     ">>> [cid for cid, _ in hybrid_search(index, 'chain', 1)]\n['a']",
     "depth = 1: can a chunk that both retrievers rank second come back?",
     "Keep only the ids of each ranking.",
     "Cut after fusing, not before."),
    # --- evaluate.py
    ("evaluate.py", "first_hit", "The rank of the first hit", ["eval"],
     "To measure a retriever, find where in its list the first chunk that holds the answer is.",
     "ranked_ids are chunk ids, best first; chunks_by_id maps id to chunk. Return the rank (from 1) of the first "
     "chunk that contains the gold span, or None.",
     ">>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}}\n>>> first_hit(['x'], chunks, {'doc': 'd', 'start': 1, 'end': 3})\n1",
     "The answer straddles two chunks, both retrieved. What is first_hit?",
     "enumerate with start=1.",
     "contains does the test."),
    ("evaluate.py", "recall_at_k", "Recall at k, end to end", ["eval"],
     "End-to-end recall@k: for how many questions does the answer reach the top k? Each item is {'q', 'gold', ...}; "
     "retrieve(question, k) returns chunk ids.",
     "Call retrieve(item['q'], k) for each item and keep only its first k ids. Return the share of items whose "
     "first_hit is not None.",
     ">>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}}\n"
     ">>> recall_at_k(lambda q, k: ['x'], [{'q': '?', 'gold': {'doc': 'd', 'start': 0, 'end': 2}}], chunks, 1)\n1.0",
     "A retriever returns 10 ids when asked for 3. Which of them count?",
     "Cut what retrieve returns: it may give more than k.",
     "True counts as 1 in a sum."),
    ("evaluate.py", "mean_reciprocal_rank", "MRR", ["eval"],
     "Recall@k says whether the answer is in the top k; not how high. A reranker moves it up: MRR sees that.",
     "For each item, the rank of the first hit in the first k ids of retrieve(item['q'], k); add 1 / rank, or 0 "
     "if none. Return the mean over all items.",
     ">>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}, 'y': {'doc': 'e', 'start': 0, 'end': 5}}\n"
     ">>> mean_reciprocal_rank(lambda q, k: ['y', 'x'], [{'q': '?', 'gold': {'doc': 'd', 'start': 0, 'end': 2}}], chunks, 2)\n0.5",
     "Three questions with hits at ranks 1, 2 and none: the MRR?",
     "Questions without a hit still count in the mean.",
     "first_hit already gives the rank."),
    ("evaluate.py", "chunking_experiment", "The chunking experiment", ["eval", "chunks"],
     "Which chunk size and overlap? Measure: the same questions, the same TF-IDF, the same k; only the chunking "
     "changes, so a change in recall is the chunking's.",
     "For each (size, overlap): chunk every document (documents is {doc_id: text}), build_index, retrieve with "
     "search's ids. Return rows {'size', 'overlap', 'chunks': how many, 'recall': recall_at_k}.",
     ">>> rows = chunking_experiment({'d': 'abc def'}, [{'q': 'def', 'gold': {'doc': 'd', 'start': 4, 'end': 7}}], [(7, 0)], 1)\n"
     ">>> rows[0]['chunks'], rows[0]['recall']\n(1, 1.0)",
     "Whole documents as chunks give the best recall. Why not use them?",
     "recall_at_k wants chunks_by_id for the chunks of this setting.",
     "A new index for every setting."),
    # --- rerank.py
    ("rerank.py", "coverage", "How much of the question", ["rerank"],
     "A reranker reads the question and one candidate together. Its first signal: how many of the question's "
     "content words (not STOPWORDS; content() is given) the candidate has.",
     "Return the share of the distinct content words of query_tokens that appear in doc_tokens; 0.0 if the query "
     "has none.",
     ">>> coverage(['the', 'chain', 'price'], ['chain'])\n0.5",
     "'How long is the warranty?' against a chunk that says 'warranty': what coverage?",
     "content() drops the stopwords.",
     "Use sets: a repeated word counts once."),
    ("rerank.py", "bigram_share", "Words in the right order", ["rerank"],
     "A bag of words cannot tell 'brake pads' from 'pads, brake'. Pairs of neighbouring words can: the order the "
     "question uses.",
     "Take the content words of each, in order. Return the share of the query's adjacent pairs that are also "
     "adjacent pairs of the doc; 0.0 if the query has no pair.",
     ">>> bigram_share(['brake', 'pads'], ['new', 'brake', 'pads'])\n1.0",
     "'when are brake pads replaced' against 'pads for the brake': what share?",
     "zip(words, words[1:]) gives the pairs.",
     "Compare sets of pairs."),
    ("rerank.py", "rerank_score", "One score per pair", ["rerank"],
     "Pointwise: one score for one (question, candidate) pair. A cross-encoder would run a transformer over both "
     "texts; this stand-in adds the two signals.",
     "Tokenize both texts; return coverage + bigram_share.",
     ">>> rerank_score('brake pads', 'Brake pads.')\n2.0",
     "What is the highest score possible?",
     "tokenize both, once.",
     "Pass the query's tokens first."),
    ("rerank.py", "rerank", "Rerank the candidates", ["rerank"],
     "Retrieve deep, rerank few: the reranker scores the candidates retrieval found, and keeps the best k. It "
     "cannot find what retrieval missed.",
     "Return [(id, rerank_score(query, texts[id]))] for the candidate ids, best first, equal scores in candidate "
     "order, cut to k.",
     ">>> rerank('brake pads', ['a', 'b'], {'a': 'Pads.', 'b': 'Brake pads.'}, 1)\n[('b', 2.0)]",
     "Retrieval found the answer at rank 15 of 20. Can reranking fix recall@3? Could it at rank 25?",
     "A stable sort keeps the candidate order on ties.",
     "Cut at k after sorting."),
    # --- cite.py
    ("cite.py", "supporting", "Which sources support a claim", ["cite"],
     "A model's answer cites sources. Check it: a claim is supported by a source that holds enough of the claim's "
     "content words. A lexical test: it catches an invented number, not a subtle misreading.",
     "context is [(id, text)]. Return the ids whose coverage of the claim (tokens of the claim, tokens of the text) "
     "is at least threshold.",
     ">>> supporting('Costs 15 euros.', [('a', 'It costs 15 euros.'), ('b', 'Free.')])\n['a']",
     "The claim says 20 euros, the source 15. With 4 of 5 words shared, is it supported at 0.6?",
     "coverage from rerank.py does the counting.",
     "The claim's words are the ones to be covered."),
    ("cite.py", "unsupported", "Flag what nothing supports", ["cite"],
     "An unsupported sentence reads exactly like a supported one. Each claim, each sentence, is checked on its own.",
     "Return the sentences of answer (sentences() is given) that no source of the context supports.",
     ">>> unsupported('It costs 15 euros. It is blue.', [('a', 'It costs 15 euros.')])\n['It is blue.']",
     "An answer of three sentences, two supported. Is the answer supported?",
     "supporting returns an empty list when nothing supports.",
     "One call per sentence."),
    ("cite.py", "bad_citations", "Citations that do not hold", ["cite"],
     "A citation can be wrong even when the claim is true: it points at a source that does not say it, or at one "
     "the model was never shown.",
     "Return the ids in cites that are not among supporting(claim, context, threshold), in the order cited.",
     ">>> bad_citations('Costs 15 euros.', ['a', 'b'], [('a', 'It costs 15 euros.'), ('b', 'Free.')])\n['b']",
     "The model cites 'x#4', which is not in the context. Good or bad?",
     "Compute the supporting ids once.",
     "An id outside the context supports nothing."),
    # --- tenant.py
    ("tenant.py", "tenant_add", "One table per tenant", ["tenant"],
     "Two customers share the service. An embedding is the document, lightly encoded: a vector of one tenant must "
     "never come back to the other. The store is {tenant: {chunk_id: vector}}.",
     "Store a copy of vector at store[tenant][chunk_id], creating the tenant's table if needed. An empty or "
     "missing tenant: ValueError.",
     ">>> store = {}; tenant_add(store, 'alder', 'a#0', {'x': 1.0}); store\n{'alder': {'a#0': {'x': 1.0}}}",
     "Both tenants have a chunk called 'faq#0'. How many entries?",
     "dict.setdefault creates the table.",
     "dict(vector) is a copy."),
    ("tenant.py", "tenant_search", "Search one tenant", ["tenant"],
     "With a shared index and a tenant filter, one forgotten filter leaks. Here the tenant is a required argument, "
     "and the search can only read that tenant's table: the leak cannot be written.",
     "Empty or missing tenant: ValueError. Return the k best (id, sparse_dot(query, vector)) over store's table for "
     "tenant only (none: []), best first, ties in insertion order.",
     ">>> tenant_search({'a': {'x': {'t': 1.0}}, 'b': {'y': {'t': 2.0}}}, 'a', {'t': 1.0}, 5)\n[('x', 1.0)]",
     "Which function would you have to write to let one tenant read another's vectors?",
     "store.get(tenant, {}) for a tenant with nothing stored.",
     "Same sort as search in index.py."),
    # --- generate.py
    ("generate.py", "select_context", "Fill the context", ["generate"],
     "Every chunk in the prompt costs tokens, and a model reads a long prompt badly. The context gets a budget of "
     "characters, filled in rank order.",
     "Return [(id, texts[id])] for ranked_ids in order while the total length stays within budget. Stop at the first "
     "chunk that does not fit.",
     ">>> select_context(['a', 'b'], {'a': 'xxxx', 'b': 'yyyy'}, 6)\n[('a', 'xxxx')]",
     "Why stop at the first chunk that does not fit, instead of skipping it and trying the next?",
     "Keep a running total of characters.",
     "A chunk that exactly fills the budget fits."),
    ("generate.py", "build_prompt", "A prompt with source ids", ["generate"],
     "The model can cite only what it can name. Each source goes into the prompt with its chunk id, so the answer "
     "can point back, and a wrong answer can be traced.",
     "Return one string of lines joined by newlines: INSTRUCTION (given), then '[id] text' for each source in order, "
     "then 'Question: ' followed by the question.",
     ">>> print(build_prompt('Why?', [('a#0', 'Because.')]).split(chr(10))[1])\n[a#0] Because.",
     "What can the model not do if the ids are left out?",
     "A list of lines, then one join.",
     "An f-string per source."),
    ("generate.py", "rag_answer", "Answer one question", ["generate"],
     "Generation, last: the ranked chunks become a context, the context a prompt, the prompt an answer. The ids "
     "travel with it.",
     "select_context with the budget, build_prompt, call llm(prompt) once: it returns {'text', 'cites'}. Return "
     "{'answer': its text, 'cites': its cites, 'context': the ids of the context}.",
     ">>> rag_answer('?', ['a'], {'a': 'Yes.'}, lambda p: {'text': 'Yes.', 'cites': ['a']}, 100)['context']\n['a']",
     "The model answers wrongly. Which of the three fields tells you whether it had the right chunk?",
     "The context ids are the first items of select_context's pairs.",
     "Keep the model's cites as they are; cite.py checks them."),
    # --- diagnose.py
    ("diagnose.py", "answer_matches", "Is the answer right?", ["diagnose"],
     "To find where an answer got lost, first decide whether it is right: the expected words appear in it.",
     "Return True if expected appears in answer, comparing in lowercase with every run of whitespace made one "
     "space.",
     ">>> answer_matches('Open  at 9 AM.', 'at 9 am')\nTrue",
     "The answer is '30 days', the expected words 'within 30 days'. A match?",
     "' '.join(s.split()) squeezes the spaces.",
     "The expected words go inside the answer, not the other way round."),
    ("diagnose.py", "diagnose", "The first layer that lost it", ["diagnose"],
     "A wrong answer invites a new prompt. But if the answer never reached the context, no prompt fixes it. Check "
     "the layers in order.",
     "Return 'not in collection' if no chunk holds item's gold; else 'not retrieved' if first_hit of retrieved is "
     "None; else 'dropped by reranker' if first_hit of shown is None; else 'not used by the model' if the answer "
     "does not match item['answer']; else 'ok'.",
     ">>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 9}}\n"
     ">>> diagnose({'gold': {'doc': 'd', 'start': 1, 'end': 4}, 'answer': 'yes'}, chunks, [], [], 'yes')\n'not retrieved'",
     "The answer is right, but no retrieved chunk holds it. Which layer do you blame?",
     "contains and first_hit are already written.",
     "Return at the first layer that fails."),
    ("diagnose.py", "tally", "Count the failures", ["diagnose"],
     "Over a whole evaluation set, the counts per layer say where to work next: chunking, retrieval, reranking or "
     "the prompt.",
     "Return {layer: how many times it appears in diagnoses} for every layer of LAYERS, in that order, zeros "
     "included.",
     ">>> tally(['ok'])['ok']\n1",
     "Most failures are 'not retrieved'. Is a better prompt the fix?",
     "A dict comprehension over LAYERS.",
     "list.count."),
]


def main():
    out = []
    for i, (file, target, title, tags, context, task, example, predict, h1, h2) in enumerate(ROWS, 1):
        out.append({"id": i, "file": file, "title": title, "target": target, "optional": False, "tags": tags,
                    "context": context, "task": task, "example": example, "predict": predict, "hints": [h1, h2]})
    path = pathlib.Path(__file__).resolve().parent.parent / "lessons.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(out)} lessons written to {path.name}")


if __name__ == "__main__":
    main()
