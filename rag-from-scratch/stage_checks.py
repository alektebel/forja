"""One check per stage. Reading this file gives the answers away: try the stage first.

A check may use what earlier stages built, but it judges only the function its own stage
names. Expected values are written out here, or computed here without your code.
"""

import math
import re


# --- helpers, written without your code -------------------------------------------

def _near(got, want, what, tol=1e-9):
    assert isinstance(got, (int, float)) and not isinstance(got, bool), f"{what}: return a number; got {got!r}"
    assert math.isclose(got, want, rel_tol=tol, abs_tol=tol), f"{what} should be {want:.6g}; got {got:.6g}"


def _refuses(exc, what, call):
    try:
        call()
    except exc:
        return
    except Exception as other:  # noqa: BLE001
        raise AssertionError(f"{what}: raise {exc.__name__}, not {type(other).__name__}: {other}")
    raise AssertionError(f"{what}: raise {exc.__name__}")


def _ids(rows):
    assert isinstance(rows, list), f"return a list of (id, score) rows; got {type(rows).__name__}"
    for row in rows:
        assert isinstance(row, tuple) and len(row) == 2, f"each row is an (id, score) pair; got {row!r}"
    return [key for key, _ in rows]


def _tok(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def _idf(token_lists):
    n, df = len(token_lists), {}
    for tokens in token_lists:
        for t in set(tokens):
            df[t] = df.get(t, 0) + 1
    return {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}


def _tfidf(tokens, idf):
    counts = {}
    for t in tokens:
        if t in idf:
            counts[t] = counts.get(t, 0) + 1
    vec = {t: (1 + math.log(c)) * idf[t] for t, c in counts.items()}
    n = math.sqrt(sum(w * w for w in vec.values()))
    return {t: w / n for t, w in vec.items()} if n else vec


def _bm25(docs, query, k1=1.5, b=0.75):  # noqa: C901
    n = len(docs)
    avgdl = sum(len(t) for t in docs.values()) / n
    df = {}
    for tokens in docs.values():
        for t in set(tokens):
            df[t] = df.get(t, 0) + 1
    out = {}
    for cid, tokens in docs.items():
        s = 0.0
        for t in set(_tok(query)):
            tf = tokens.count(t)
            if tf:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(tokens) / avgdl))
        out[cid] = s
    return out


def _recall(documents, items, size, overlap, k):
    """recall@k of the exact TF-IDF search over fixed-size chunks, written here without your code."""
    chunks = []
    for doc_id, text in documents.items():
        start = 0
        while start < len(text):
            chunks.append((f"{doc_id}#{len(chunks)}", doc_id, start, min(start + size, len(text))))
            if start + size >= len(text):
                break
            start += size - overlap
    tokens = [_tok(documents[d][s:e]) for _, d, s, e in chunks]
    idf = _idf(tokens)
    vectors = [_tfidf(t, idf) for t in tokens]
    hits = 0
    for item in items:
        q = _tfidf(_tok(item["q"]), idf)
        scores = [sum(w * v.get(t, 0.0) for t, w in q.items()) for v in vectors]
        top = sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]
        g = item["gold"]
        hits += any(chunks[i][1] == g["doc"] and chunks[i][2] <= g["start"] and g["end"] <= chunks[i][3] for i in top)
    return hits / len(items)


def _rrf(rankings, c=60):
    scores = {}
    for ranking in rankings:
        for rank, key in enumerate(ranking, start=1):
            scores[key] = scores.get(key, 0.0) + 1 / (c + rank)
    return sorted(scores.items(), key=lambda row: -row[1])


def _chunks(pairs):
    """Chunks from (id, text) pairs, each its own document."""
    return [{"id": cid, "doc": cid.split("#")[0], "start": 0, "end": len(text), "text": text} for cid, text in pairs]


SHOP = _chunks([
    ("ret#0", "Return any unused item within 30 days for a refund."),
    ("ret#1", "Refunds go back to the card within 5 business days."),
    ("war#0", "Every frame has a lifetime warranty. Chains and brakes are covered for two years."),
    ("shp#0", "Orders ship the same day. Express delivery costs 15 euros and arrives the next day."),
    ("mnt#0", "Clean the chain every 300 kilometres. Replace the chain when it has stretched. The chain wears."),
    ("hrs#0", "The store opens at 9 am. The store closes at 7 pm on Saturday and the store is closed on Sunday."),
])


# --- chunks.py ----------------------------------------------------------------------

def s01():
    from chunks import spans
    got = spans(10, 4, 0)
    assert got == [(0, 4), (4, 8), (8, 10)], f"10 characters, windows of 4, no overlap; got {got!r}"
    got = spans(10, 4, 1)
    assert got == [(0, 4), (3, 7), (6, 10)], f"Overlap 1: each window starts 3 after the last; got {got!r}"
    got = spans(8, 4, 2)
    assert got == [(0, 4), (2, 6), (4, 8)], (
        f"The window (4, 8) reaches the end: stop there, with no extra window (6, 8) inside it; got {got!r}")
    got = spans(9, 5, 2)
    assert got == [(0, 5), (3, 8), (6, 9)], f"The last window is cut at n = 9, not padded to (6, 11); got {got!r}"
    assert spans(0, 4, 0) == [], "An empty text has no chunks"
    _refuses(ValueError, "size 0", lambda: spans(10, 0, 0))
    _refuses(ValueError, "overlap = size never moves forward", lambda: spans(10, 4, 4))
    _refuses(ValueError, "a negative overlap", lambda: spans(10, 4, -1))


def s02():
    from chunks import chunk_document
    text = "ab cd efgh ij"
    got = chunk_document("d1", text, 5, 2)
    assert isinstance(got, list) and got, f"Return a list of chunks; got {got!r}"
    assert [c.get("id") for c in got] == ["d1#0", "d1#1", "d1#2", "d1#3"], (
        f"Ids are doc_id#0, doc_id#1, ... in order; got {[c.get('id') for c in got]}")
    for c in got:
        assert set(c) >= {"id", "doc", "start", "end", "text"}, f"A chunk has id, doc, start, end, text; got {c}"
        assert c["doc"] == "d1", "Each chunk names its document"
        assert c["text"] == text[c["start"]:c["end"]], (
            f"text[start:end] must be the chunk's text, exactly (no strip): {c}")
    assert [(c["start"], c["end"]) for c in got] == [(0, 5), (3, 8), (6, 11), (9, 13)], "The windows of spans"


def s03():
    from chunks import sentence_chunks
    text = "Aa bb. Cc dd ee. Ff. Gg hh ii jj kk ll."
    got = sentence_chunks("s", text, 20)
    assert [c["text"] for c in got] == ["Aa bb. Cc dd ee. Ff.", "Gg hh ii jj kk ll."], (
        f"max 20: the first three sentences span 20 characters (0 to 20), so they fit; got {[c['text'] for c in got]}")
    assert [c["id"] for c in got] == ["s#0", "s#1"], "Ids as in chunk_document"
    for c in got:
        assert c["text"] == text[c["start"]:c["end"]] and c["doc"] == "s", f"Offsets must point into the text: {c}"
    got = sentence_chunks("s", text, 19)
    assert [c["text"] for c in got] == ["Aa bb. Cc dd ee.", "Ff.", "Gg hh ii jj kk ll."], (
        "max 19: from the start of the first sentence to the end of 'Ff.' is 20 characters, spaces "
        f"included: too many; got {[c['text'] for c in got]}")
    got = sentence_chunks("s", text, 12)
    assert [c["text"] for c in got] == ["Aa bb.", "Cc dd ee.", "Ff.", "Gg hh ii jj kk ll."], (
        f"A sentence longer than max_chars is a chunk of its own, not cut and not dropped; got {[c['text'] for c in got]}")


def s04():
    from chunks import contains
    chunk = {"id": "d#1", "doc": "d", "start": 10, "end": 20, "text": "x" * 10}
    assert contains(chunk, {"doc": "d", "start": 10, "end": 20}) is True, "The span fills the chunk exactly: it is held"
    assert contains(chunk, {"doc": "d", "start": 12, "end": 15}) is True, "Inside"
    assert contains(chunk, {"doc": "d", "start": 9, "end": 15}) is False, "The span starts before the chunk: only part of it is held"
    assert contains(chunk, {"doc": "d", "start": 15, "end": 21}) is False, "The span ends after the chunk"
    assert contains(chunk, {"doc": "e", "start": 12, "end": 15}) is False, "The same offsets in another document"


# --- text.py ------------------------------------------------------------------------

def s05():
    from text import tokenize
    got = tokenize("Hello, World! 2 e-bikes")
    assert got == ["hello", "world", "2", "e", "bikes"], (
        f"Lowercase runs of letters and digits; punctuation splits; got {got!r}")
    assert tokenize("  ") == [], "No words"


def s06():
    from text import document_frequency
    got = document_frequency([["a", "b", "a"], ["b"], []])
    assert got == {"a": 1, "b": 2}, f"a is in one list (twice there, but counted once), b in two; got {got!r}"
    assert document_frequency([]) == {}, "No lists, no terms"


def s07():
    from text import smooth_idf
    got = smooth_idf({"rare": 1, "everywhere": 3}, 3)
    _near(got["rare"], math.log(4 / 2) + 1, "rare (in 1 of 3): ln(4 / 2) + 1")
    _near(got["everywhere"], 1.0, "A term in all 3 documents: ln(4 / 4) + 1 = 1, never 0 and never negative")
    _near(smooth_idf({"t": 4}, 9)["t"], math.log(10 / 5) + 1, "In 4 of 9: ln(10 / 5) + 1")


def s08():
    from text import tf_idf
    got = tf_idf(["a", "a", "b", "z"], {"a": 2.0, "b": 1.0})
    assert set(got) == {"a", "b"}, f"z has no idf: it is left out; got terms {set(got)}"
    a, b = (1 + math.log(2)) * 2.0, 1.0
    n = math.sqrt(a * a + b * b)
    _near(got["a"], a / n, "a: (1 + ln 2) * 2, then the vector scaled to length 1")
    _near(got["b"], b / n, "b: (1 + ln 1) * 1, then scaled")
    assert tf_idf(["z"], {"a": 1.0}) == {}, "Nothing known: an empty vector, with no division by zero"


def s09():
    from text import sparse_dot
    _near(sparse_dot({"a": 1.0, "b": 2.0}, {"b": 3.0, "c": 4.0}), 6.0, "Only b is in both: 2 * 3")
    _near(sparse_dot({"x": 0.5}, {}), 0.0, "Nothing in common")
    big = {f"t{i}": 1.0 for i in range(50)}
    _near(sparse_dot({"t3": 2.0, "q": 1.0}, big), 2.0, "A term missing from one vector counts 0")


# --- index.py -----------------------------------------------------------------------

def s10():
    from index import build_index
    index = build_index(SHOP)
    assert set(index) >= {"idf", "vectors", "tokens"}, f"Return idf, vectors and tokens; got {set(index)}"
    tokens = {c["id"]: _tok(c["text"]) for c in SHOP}
    assert index["tokens"] == tokens, "tokens[id] is tokenize(chunk text)"
    idf = _idf(list(tokens.values()))
    assert set(index["idf"]) == set(idf), "idf has every term of the chunks"
    _near(index["idf"]["chain"], idf["chain"], "idf of chain: smooth_idf over the 6 chunks (n = the number of chunks)")
    assert list(index["vectors"]) == [c["id"] for c in SHOP], "One vector per chunk, in order"
    want = _tfidf(tokens["mnt#0"], idf)
    _near(index["vectors"]["mnt#0"]["chain"], want["chain"], "The vector of mnt#0 is tf_idf of its tokens")


def s11():
    from index import build_index, search
    index = build_index(SHOP)
    got = search(index, "Chain warranty?", 2)
    q = _tfidf(_tok("Chain warranty?"), index["idf"])
    want = sorted(((cid, sum(w * v.get(t, 0.0) for t, w in q.items())) for cid, v in index["vectors"].items()),
                  key=lambda r: -r[1])[:2]
    assert _ids(got) == [c for c, _ in want], (
        f"The 2 best chunks by cosine for 'Chain warranty?' (tokenized like a chunk); got {_ids(got)}")
    _near(got[0][1], want[0][1], "The cosine of the best")
    got = search(index, "zebra", 3)
    assert _ids(got) == ["ret#0", "ret#1", "war#0"], (
        f"A word no chunk has: every score is 0, a tie, so insertion order; got {_ids(got)}")


# --- bm25.py ------------------------------------------------------------------------

def s12():
    from bm25 import bm25_idf
    _near(bm25_idf(1, 10), math.log(1 + 9.5 / 1.5), "In 1 of 10 documents")
    got = bm25_idf(10, 10)
    assert got > 0, f"A term in every document is worth little, but never less than 0; got {got}"
    _near(got, math.log(1 + 0.5 / 10.5), "In 10 of 10")
    _near(bm25_idf(3, 4), math.log(1 + 1.5 / 3.5), "In 3 of 4")


def s13():
    from bm25 import bm25_term
    _near(bm25_term(0, 10, 10), 0.0, "A term not in the document adds nothing")
    _near(bm25_term(1, 10, 10), 1.0, "tf 1 in an average-length document: 2.5 / 2.5")
    _near(bm25_term(3, 10, 10), 7.5 / 4.5, "tf 3: 3 * 2.5 / (3 + 1.5)")
    _near(bm25_term(3, 20, 10), 7.5 / (3 + 1.5 * (0.25 + 1.5)), "A document twice the average length scores lower")
    _near(bm25_term(3, 20, 10, b=0.0), 7.5 / 4.5, "b = 0: length does not matter")
    _near(bm25_term(2, 10, 10, k1=1.2), 2 * 2.2 / 3.2, "k1 = 1.2")
    got = bm25_term(1000, 10, 10)
    assert got < 2.5, f"A term repeated 1000 times is worth less than k1 + 1 = 2.5: it saturates; got {got}"


def s14():
    from bm25 import bm25_search
    from index import build_index
    index = build_index(SHOP)
    for query in ("store chain", "chain chain brakes", "the refund"):
        want = _bm25(index["tokens"], query)
        got = bm25_search(index, query, 6)
        assert sorted(_ids(got)) == sorted(want), f"{query!r}: one row per chunk when k = 6"
        for cid, s in got:
            _near(s, want[cid], f"{query!r}: the BM25 score of {cid} (each query word once)")
        assert [s for _, s in got] == sorted((s for _, s in got), reverse=True), "Best first"
    assert len(bm25_search(index, "chain", 2)) == 2, "Cut to k"
    want = _bm25(index["tokens"], "store chain", k1=0.5, b=0.2)
    for cid, s in bm25_search(index, "store chain", 6, k1=0.5, b=0.2):
        _near(s, want[cid], f"k1 = 0.5 and b = 0.2: pass them on to bm25_term ({cid})")


# --- fuse.py ------------------------------------------------------------------------

def s15():
    from fuse import rrf
    got = rrf([["a", "b"], ["b", "c"]])
    assert _ids(got) == ["b", "a", "c"], f"b is in both lists; got {_ids(got)}"
    _near(got[0][1], 1 / 62 + 1 / 61, "b: 1 / (60 + 2) + 1 / (60 + 1), ranks from 1")
    _near(got[1][1], 1 / 61, "a: first in one list")
    got = rrf([["y", "x"], ["x", "y"]])
    assert _ids(got) == ["y", "x"], f"x and y tie: y was met first (not the alphabet); got {_ids(got)}"
    got = rrf([["a", "b"], ["b"]], c=1)
    _near(dict(got)["b"], 1 / 3 + 1 / 2, "c = 1: b gets 1 / (1 + 2) + 1 / (1 + 1)")


def s16():
    import bm25
    import fuse
    import index
    asked = []

    def ranking(name, order):
        def run(ix, query, k):
            asked.append((name, k))
            return [(cid, 1.0 / (i + 1)) for i, cid in enumerate(order[:k])]
        return run
    saved = fuse.search, fuse.bm25_search, index.search, bm25.bm25_search
    try:
        fuse.search = index.search = ranking("search", ["a", "b", "c", "d", "e"])
        fuse.bm25_search = bm25.bm25_search = ranking("bm25_search", ["e", "d", "c", "x", "y"])
        got = fuse.hybrid_search({}, "q", 3, 5)
        assert sorted(asked) == [("bm25_search", 5), ("search", 5)], (
            f"Ask search and bm25_search for depth = 5 rows each; you asked {asked}")
        assert _ids(got) == ["e", "d", "c"], (
            f"Fused over both lists of 5, e (5th and 1st), d and c lead; cut to k = 3 after fusing; got {_ids(got)}")
        _near(got[0][1], 1 / 65 + 1 / 61, "The score of e")
        fuse.search = index.search = ranking("search", ["a", "b"])
        fuse.bm25_search = bm25.bm25_search = ranking("bm25_search", ["b", "a"])
        assert _ids(fuse.hybrid_search({}, "q", 2, 2)) == ["a", "b"], (
            "a and b tie: fuse search's list first, then bm25_search's, so a is met first")
    finally:
        fuse.search, fuse.bm25_search, index.search, bm25.bm25_search = saved


# --- evaluate.py --------------------------------------------------------------------

_C = {c["id"]: c for c in [
    {"id": "d#0", "doc": "d", "start": 0, "end": 10, "text": ""},
    {"id": "d#1", "doc": "d", "start": 8, "end": 18, "text": ""},
    {"id": "e#0", "doc": "e", "start": 0, "end": 10, "text": ""}]}


def s17():
    from evaluate import first_hit
    gold = {"doc": "d", "start": 12, "end": 15}
    assert first_hit(["e#0", "d#0", "d#1"], _C, gold) == 3, "d#1 (8 to 18) holds 12 to 15; it is third (ranks from 1)"
    assert first_hit(["d#1", "d#0"], _C, {"doc": "d", "start": 8, "end": 10}) == 1, "Both hold it: the first counts"
    assert first_hit(["d#0", "e#0"], _C, gold) is None, "d#0 ends at 10: no chunk holds 12 to 15"


def _items():
    return [{"q": "one", "gold": {"doc": "d", "start": 12, "end": 15}},
            {"q": "two", "gold": {"doc": "e", "start": 2, "end": 4}},
            {"q": "three", "gold": {"doc": "d", "start": 1, "end": 2}}]


def s18():
    from evaluate import recall_at_k
    answers = {"one": ["e#0", "d#1"], "two": ["e#0"], "three": ["d#1", "e#0", "d#0"]}
    asked = []

    def retrieve(q, k):
        asked.append(k)
        return answers[q]                    # ignores k: more than k can come back
    got = recall_at_k(retrieve, _items(), _C, 2)
    assert set(asked) == {2}, f"Call retrieve(question, k) with k; got {asked}"
    _near(got, 2 / 3, "one: hit at 2, two: hit at 1, three: its chunk is third, past k = 2")
    _near(recall_at_k(retrieve, _items(), _C, 1), 1 / 3, "k = 1: only two hits")


def s19():
    from evaluate import mean_reciprocal_rank
    answers = {"one": ["e#0", "d#1"], "two": ["e#0"], "three": ["d#1", "e#0", "d#0"]}
    retrieve = lambda q, k: answers[q]
    _near(mean_reciprocal_rank(retrieve, _items(), _C, 3), (1 / 2 + 1 + 1 / 3) / 3, "1/2, 1 and 1/3: the mean")
    _near(mean_reciprocal_rank(retrieve, _items(), _C, 2), (1 / 2 + 1 + 0) / 3,
          "k = 2: three's hit at rank 3 is past k and counts 0, but it is still in the mean")


def s20():
    from evaluate import chunking_experiment
    documents = {"a": "The frame has a lifetime warranty. Brakes are covered for two years.",
                 "b": "Orders ship the same day. Express delivery costs 15 euros."}
    items = [{"q": "lifetime warranty frame", "gold": {"doc": "a", "start": 16, "end": 33}},
             {"q": "express delivery cost", "gold": {"doc": "b", "start": 26, "end": 57}}]
    rows = chunking_experiment(documents, items, [(20, 0), (40, 10), (200, 0)], 1)
    assert [(r.get("size"), r.get("overlap")) for r in rows] == [(20, 0), (40, 10), (200, 0)], (
        f"One row per (size, overlap), in order; got {rows}")
    assert [r["chunks"] for r in rows] == [4 + 3, 2 + 2, 1 + 1], (
        f"The number of chunks over both documents; got {[r['chunks'] for r in rows]}")
    assert [r["recall"] for r in rows] == [0.0, 0.5, 1.0], (
        f"Windows of 20 cut both answers in two; of 40 with overlap 10, one survives; whole documents hold "
        f"both. recall@1 per row; got {[r['recall'] for r in rows]}")
    import docs
    items = [i for i in docs.eval_set() if i["gold"]["doc"] in docs.DOCS][::2]
    settings = [(80, 0), (80, 40), (160, 80)]
    rows = chunking_experiment(docs.collection(), items, settings, 2)
    for row, (size, overlap) in zip(rows, settings):
        _near(row["recall"], _recall(docs.collection(), items, size, overlap, 2),
              f"The shop documents, size {size}, overlap {overlap}, k = 2: recall")


# --- rerank.py ----------------------------------------------------------------------

def s21():
    from rerank import coverage
    q = ["how", "long", "is", "the", "warranty", "warranty", "frame"]
    _near(coverage(q, ["frame", "lifetime", "steel"]), 0.5, (
        "The content words of the question are warranty and frame (the rest are STOPWORDS, the repeat "
        "counts once): 1 of 2 found"))
    _near(coverage(["the", "is"], ["the"]), 0.0, "A question of stopwords only has nothing to cover: 0.0")
    _near(coverage(["chain", "cost"], ["chain", "cost", "chain"]), 1.0, "Both found")


def s22():
    from rerank import bigram_share
    q = ["brake", "pads", "should", "be", "replaced"]
    _near(bigram_share(q, ["the", "brake", "pads", "are", "replaced"]), 1.0, (
        "Content words of the query: brake pads replaced; pairs (brake, pads) and (pads, replaced); the doc's "
        "content words brake pads replaced have both"))
    _near(bigram_share(q, ["pads", "brake", "replaced"]), 0.0, "Pairs are in order: (pads, brake) is not (brake, pads)")
    _near(bigram_share(q, ["brake", "pads", "worn"]), 0.5, "One of the two pairs")
    _near(bigram_share(["the", "chain"], ["chain"]), 0.0, "One content word makes no pair: 0.0")


def s23():
    from rerank import rerank_score
    _near(rerank_score("When are brake pads replaced?", "Brake pads are replaced when worn."), 2.0,
          "All content words found (1.0) and both pairs adjacent (1.0)")
    _near(rerank_score("brake pads replaced", "Pads, then the brake, get replaced."), 1.0, "Coverage 1.0, no pair in order")
    _near(rerank_score("brake pads replaced", "Brake cables."), 1 / 3, "Coverage 1 of 3, no pair")


def s24():
    from rerank import rerank
    texts = {"a": "Brake cables.", "b": "Brake pads are replaced when worn.", "c": "Pads, brake, replaced.",
             "d": "Brake pads are replaced at once."}
    got = rerank("brake pads replaced", ["a", "d", "c", "b"], texts, 3)
    assert _ids(got) == ["d", "b", "c"], (
        f"d and b score 2.0 (d came first in the candidates), c 1.0, a 1/3; cut to 3; got {_ids(got)}")
    _near(got[0][1], 2.0, "The score of d")


# --- cite.py ------------------------------------------------------------------------

CTX = [("a#0", "Express delivery costs 15 euros and arrives the next day."),
       ("b#0", "Standard delivery takes two to four days."),
       ("c#0", "Express shipping exists.")]


def s25():
    from cite import supporting
    assert supporting("Express delivery costs 15 euros.", CTX) == ["a#0"], (
        "Content words: express delivery costs 15 euros; only a#0 has them all")
    got = supporting("Express delivery costs 20 euros.", CTX)
    assert got == ["a#0"], f"4 of 5 content words (0.8) reach the threshold 0.6; got {got}"
    assert supporting("Express delivery costs 20 dollars.", CTX) == ["a#0"], "3 of 5 = 0.6: reaching counts"
    assert supporting("Express delivery costs 20 dollars.", CTX, threshold=0.7) == [], "3 of 5 is below 0.7"
    got = supporting("Express shipping.", CTX)
    assert got == ["c#0"], (
        f"Coverage is the share of the CLAIM's words found in the source, not the other way; got {got}")


def s26():
    from cite import unsupported
    answer = "Express delivery costs 15 euros. It is free on Sundays. Standard delivery takes two to four days."
    got = unsupported(answer, CTX)
    assert got == ["It is free on Sundays."], f"Check each sentence on its own: one has no support; got {got!r}"
    assert unsupported("Express delivery costs 15 euros.", CTX) == [], "Supported: nothing to flag"


def s27():
    from cite import bad_citations
    claim = "Express delivery costs 15 euros."
    assert bad_citations(claim, ["a#0"], CTX) == [], "a#0 supports the claim"
    assert bad_citations(claim, ["b#0", "a#0"], CTX) == ["b#0"], "b#0 is about standard delivery: a bad citation"
    assert bad_citations(claim, ["z#9"], CTX) == ["z#9"], "z#9 was never shown to the model: it cannot support anything"


# --- tenant.py ----------------------------------------------------------------------

def s28():
    from tenant import tenant_add
    store = {}
    vec = {"chain": 1.0}
    tenant_add(store, "alder", "x#0", vec)
    tenant_add(store, "birch", "x#0", {"bread": 1.0})
    assert store.get("alder") == {"x#0": {"chain": 1.0}} and store.get("birch") == {"x#0": {"bread": 1.0}}, (
        f"Each tenant has its own table: the same chunk id in two tenants is two entries; got {store}")
    vec["chain"] = 9.0
    assert store["alder"]["x#0"] == {"chain": 1.0}, "Store a copy: the caller's dict changed after the add"
    _refuses(ValueError, "An empty tenant", lambda: tenant_add(store, "", "y#0", {}))
    _refuses(ValueError, "No tenant at all", lambda: tenant_add(store, None, "y#0", {}))


def s29():
    from tenant import tenant_search
    store = {"alder": {"a#0": {"chain": 1.0}, "a#1": {"chain": 0.5, "store": 0.5}},
             "birch": {"b#0": {"chain": 2.0}}}
    got = tenant_search(store, "alder", {"chain": 1.0}, 5)
    assert _ids(got) == ["a#0", "a#1"], f"Only alder's chunks, best first; b#0 scores higher but is birch's; got {_ids(got)}"
    try:
        got = tenant_search(store, "cedar", {"chain": 1.0}, 5)
    except KeyError:
        raise AssertionError("A tenant with nothing stored yet finds nothing ([]), without a KeyError")
    assert got == [], "A tenant with nothing stored finds nothing"
    got = tenant_search(store, "alder", {"zebra": 1.0}, 1)
    assert _ids(got) == ["a#0"], "Ties in insertion order, cut to k"
    _refuses(ValueError, "A search with no tenant", lambda: tenant_search(store, "", {"chain": 1.0}, 5))


# --- generate.py --------------------------------------------------------------------

def s30():
    from generate import select_context
    texts = {"a": "x" * 5, "b": "y" * 10, "c": "z" * 3}
    got = select_context(["a", "b", "c"], texts, 12)
    assert got != [("a", texts["a"]), ("c", texts["c"])], (
        "b does not fit, so the context ends there: c, ranked lower, must not jump ahead")
    assert got == [("a", texts["a"])], f"a (5) fits, a + b (15) does not; got {got!r}"
    got = select_context(["a", "b", "c"], texts, 15)
    assert got == [("a", texts["a"]), ("b", texts["b"])], f"a + b is exactly 15: it fits; got {got!r}"
    assert select_context(["c", "a"], texts, 100) == [("c", texts["c"]), ("a", texts["a"])], "Rank order"


def s31():
    from generate import INSTRUCTION, build_prompt
    got = build_prompt("When?", [("a#0", "At 9."), ("b#2", "Closed Monday.")])
    assert isinstance(got, str), f"Return one string; got {type(got).__name__}"
    assert got.split("\n") == [INSTRUCTION, "[a#0] At 9.", "[b#2] Closed Monday.", "Question: When?"], (
        f"The lines: INSTRUCTION, '[id] text' per source in order, 'Question: ...'; got {got.split(chr(10))}")
    from llm import FakeLLM
    reply = FakeLLM()(build_prompt("When does the store open?", [("s#1", "The store opens at 9 am.")]))
    assert reply["cites"] == ["s#1"], f"FakeLLM could not read the sources back from your prompt: {reply}"


def s32():
    from generate import build_prompt, rag_answer
    texts = {"a": "The store opens at 9 am.", "b": "x" * 100, "c": "Parking is free."}
    prompts = []

    def llm(prompt):
        prompts.append(prompt)
        return {"text": "At 9 am.", "cites": ["c"]}
    got = rag_answer("When does it open?", ["a", "b", "c"], texts, llm, 60)
    assert len(prompts) == 1, f"Call the model once; it was called {len(prompts)} times"
    assert prompts[0] == build_prompt("When does it open?", [("a", texts["a"])]), (
        "The prompt is build_prompt of the question and select_context within the budget (b does not fit)")
    assert got == {"answer": "At 9 am.", "cites": ["c"], "context": ["a"]}, (
        f"answer and cites come from the model's reply; context is the ids the model was shown; got {got!r}")


# --- diagnose.py --------------------------------------------------------------------

def s33():
    from diagnose import answer_matches
    assert answer_matches("Refunds arrive Within  30 days.", "within 30 days") is True, (
        "Ignore case and runs of spaces")
    assert answer_matches("Within 3 days.", "within 30 days") is False, "The expected words must all be there"
    assert answer_matches("30 days", "within 30 days") is False, "The answer holds the expected words, not the other way"


def s34():
    from diagnose import diagnose
    chunks = {"d#0": {"id": "d#0", "doc": "d", "start": 0, "end": 20, "text": ""},
              "d#1": {"id": "d#1", "doc": "d", "start": 20, "end": 40, "text": ""},
              "e#0": {"id": "e#0", "doc": "e", "start": 0, "end": 20, "text": ""}}
    item = {"q": "?", "answer": "30 days", "gold": {"doc": "d", "start": 22, "end": 29}}
    assert diagnose(item, chunks, ["d#1", "e#0"], ["d#1"], "Within 30 days.") == "ok", "Found, shown, used: ok"
    assert diagnose(item, chunks, ["d#1", "e#0"], ["d#1"], "I don't know.") == "not used by the model", (
        "The chunk was in the prompt, and the answer does not have it: the model")
    assert diagnose(item, chunks, ["e#0", "d#1"], ["e#0"], "I don't know.") == "dropped by reranker", (
        "Retrieved (d#1 is in the list) but not shown to the model: the reranker, or the budget, dropped it")
    assert diagnose(item, chunks, ["e#0", "d#0"], ["e#0"], "I don't know.") == "not retrieved", (
        "d#1 holds the answer and was not retrieved")
    cut = {"doc": "d", "start": 15, "end": 25}
    got = diagnose({**item, "gold": cut}, chunks, ["d#0", "d#1"], ["d#0", "d#1"], "I don't know.")
    assert got == "not in collection", (
        f"The answer (15 to 25) crosses the border of d#0 and d#1: no chunk holds it, whatever retrieval does; got {got!r}")
    got = diagnose(item, chunks, ["e#0"], ["e#0"], "Within 30 days.")
    assert got == "not retrieved", f"A right answer with the right chunk never retrieved is luck: blame retrieval; got {got!r}"


def s35():
    from diagnose import LAYERS, tally
    got = tally(["ok", "not retrieved", "ok"])
    assert isinstance(got, dict) and list(got) == list(LAYERS), f"Every layer, in the order of LAYERS; got {got!r}"
    assert list(got.values()) == [0, 1, 0, 0, 2], f"Counts, zeros included; got {got!r}"


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 36)]
