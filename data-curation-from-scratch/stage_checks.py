"""One focused acceptance check per Data Curation From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage.
"""

import hashlib
from fractions import Fraction


# --- normalize.py -------------------------------------------------------------

def s01():
    from normalize import normalize
    assert normalize("Hello World") == "hello world", "Lowercase the text."
    assert normalize("  a \t b\n\nc  ") == "a b c", (
        "Collapse every run of whitespace (tabs, newlines) to one space and strip the ends.")
    assert normalize("ＡＢＣ　１２") == "abc 12", (
        "Full-width letters, digits and the ideographic space fold under NFKC.")
    assert normalize("let's eat, grandma") != normalize("let's eat grandma"), (
        "Keep punctuation: it can change what a document says.")
    assert normalize("") == "", "An empty text normalizes to an empty string."


def s02():
    from normalize import fingerprint
    want = hashlib.sha256("the river".encode("utf-8")).hexdigest()
    assert fingerprint("the river") == want, "Hash the normalized text's UTF-8 bytes with sha256."
    assert fingerprint("  The   RIVER ") == want, (
        "Two copies that differ only in case and spacing must share a fingerprint: "
        "normalize before hashing.")
    assert fingerprint("the rivers") != want


def s03():
    import corpus
    from normalize import exact_dedup
    kept, dropped = exact_dedup(corpus.DOCS)
    assert kept == ["d01", "d02", "d04", "d05", "d06"], (
        "Keep the first copy of each fingerprint, in input order: %r" % (kept,))
    assert dropped == {"d03": "d01"}, (
        "Map each dropped copy to the id that was kept: %r" % (dropped,))
    kept, dropped = exact_dedup([("b", "x"), ("a", "X"), ("c", "x ")])
    assert kept == ["b"] and dropped == {"a": "b", "c": "b"}, (
        "The survivor is the first in input order, not the smallest id: %r %r" % (kept, dropped))
    assert exact_dedup([]) == ([], {})


# --- shingles.py --------------------------------------------------------------

def s04():
    from shingles import shingles
    got = shingles("The cat sat on the mat", 3)
    assert got == {("the", "cat", "sat"), ("cat", "sat", "on"), ("sat", "on", "the"),
                   ("on", "the", "mat")}, "Every run of k consecutive normalized words: %r" % (got,)
    assert shingles("a b a b a", 2) == {("a", "b"), ("b", "a")}, "Shingles are a set."
    assert shingles("hello world", 3) == {("hello", "world")}, (
        "A text shorter than k words is one shingle, the whole text.")
    assert shingles("   ", 3) == set(), "An empty text has no shingles."
    assert len(shingles("one two three", 3)) == 1, "Exactly k words is one shingle."


def s05():
    from shingles import jaccard
    assert jaccard({1, 2, 3}, {2, 3, 4}) == Fraction(2, 4), "Intersection over union."
    assert isinstance(jaccard({1}, {1, 2}), Fraction), "Return an exact Fraction."
    assert jaccard(set(), set()) == 1, (
        "Two empty sets are identical, so their similarity is 1, not a ZeroDivisionError.")
    assert jaccard({1}, set()) == 0
    assert jaccard({1, 2}, {1, 2}) == 1


def s06():
    from shingles import stable_hash
    want = int.from_bytes(hashlib.blake2b(b"the cat sat", digest_size=8).digest(), "big")
    assert stable_hash(("the", "cat", "sat")) == want, (
        "blake2b with digest_size=8 over the words joined by single spaces, read big-endian. "
        "Python's hash() changes between processes, so it cannot be used.")
    assert 0 <= stable_hash(("x",)) < 2 ** 64
    assert stable_hash(("ab", "c")) != stable_hash(("a", "bc")), (
        "Join with a space so different word splits hash differently.")


# --- minhash.py ---------------------------------------------------------------

def s07():
    from minhash import PRIME, permute
    assert permute(10, 3, 4) == 34
    assert permute(PRIME, 5, 7) == 7, "Reduce modulo PRIME."
    assert permute(2 ** 64 - 1, 2 ** 40, 1) == ((2 ** 64 - 1) * 2 ** 40 + 1) % PRIME, (
        "Python ints do not overflow: compute a*x + b exactly, then take it mod PRIME.")


def s08():
    from minhash import PRIME, permute, signature
    perms = [(3, 4), (5, 1), (7, 0)]
    sig = signature({10, 2, 7}, perms)
    want = tuple(min(permute(h, a, b) for h in (10, 2, 7)) for a, b in perms)
    assert sig == want, "One minimum per permutation, in permutation order: %r" % (sig,)
    assert isinstance(sig, tuple), "Return a tuple so a signature can be hashed into a bucket."
    assert signature(set(), perms) == (PRIME, PRIME, PRIME), (
        "An empty set's signature is PRIME in every position.")


def s09():
    import corpus
    from minhash import estimate, params, signature
    from shingles import jaccard, shingles, stable_hash
    assert estimate((1, 2, 3, 4), (1, 9, 3, 9)) == Fraction(1, 2)
    try:
        estimate((1, 2), (1, 2, 3))
    except ValueError:
        pass
    else:
        raise AssertionError("Signatures of different lengths cannot be compared: raise ValueError.")
    perms = params(256)
    sets = dict((i, shingles(t)) for i, t in corpus.DOCS)
    sigs = {i: signature({stable_hash(s) for s in sets[i]}, perms) for i in sets}
    for a, b in (("d01", "d04"), ("d01", "d05"), ("d01", "d02")):
        true, est = jaccard(sets[a], sets[b]), estimate(sigs[a], sigs[b])
        assert abs(est - true) <= Fraction(1, 10), (
            "With 256 permutations the estimate for %s~%s should be within 0.1 of %s, got %s"
            % (a, b, float(true), float(est)))


# --- lsh.py -------------------------------------------------------------------

def s10():
    from lsh import bands
    assert bands((1, 2, 3, 4, 5, 6), 3) == [(1, 2), (3, 4), (5, 6)], "b bands of r consecutive rows."
    assert bands((1, 2, 3, 4), 1) == [(1, 2, 3, 4)]
    for bad in (4, 0):
        try:
            bands((1, 2, 3, 4, 5, 6), bad)
        except ValueError:
            continue
        raise AssertionError("b=%d does not divide 6 rows: raise ValueError instead of "
                             "silently dropping rows." % bad)


def s11():
    from lsh import candidates
    sigs = {"c": (1, 2, 9, 9), "a": (1, 2, 3, 4), "b": (7, 7, 3, 4), "d": (5, 6, 7, 8)}
    assert candidates(sigs, 2) == [("a", "b"), ("a", "c")], (
        "A pair is a candidate when any band matches; pairs sorted, smaller id first: %r"
        % (candidates(sigs, 2),))
    swapped = {"x": (1, 2, 3, 4), "y": (3, 4, 1, 2)}
    assert candidates(swapped, 2) == [], (
        "Key each bucket by (band index, band): equal rows in different positions do not match.")
    assert candidates({"x": (1, 1), "y": (1, 1)}, 2) == [("x", "y")], (
        "Two matching bands still give one pair.")


def s12():
    from lsh import collision_probability
    assert collision_probability(Fraction(1, 2), 1, 1) == Fraction(1, 2)
    assert collision_probability(Fraction(1, 2), 2, 2) == 1 - (1 - Fraction(1, 4)) ** 2
    assert collision_probability(1, 20, 5) == 1, "Identical documents always collide."
    assert collision_probability(0, 20, 5) == 0, "Disjoint documents never collide."
    low = collision_probability(Fraction(3, 10), 16, 4)
    high = collision_probability(Fraction(9, 10), 16, 4)
    assert low < Fraction(1, 5) and high > Fraction(99, 100), (
        "The S-curve is steep: low similarity rarely collides, high similarity almost always.")


def s13():
    from lsh import choose_bands, collision_probability
    b, r = choose_bands(64, Fraction(7, 10))
    assert b * r == 64, "b * r must use the whole signature."
    assert (b, r) == (8, 8), "For n=64, t=0.7 the curve is closest to 1/2 at b=8, r=8: got %r" % ((b, r),)
    assert choose_bands(1, Fraction(1, 2)) == (1, 1)
    p = collision_probability(Fraction(1, 2), *choose_bands(12, Fraction(1, 2)))
    for b2 in (1, 2, 3, 4, 6, 12):
        other = collision_probability(Fraction(1, 2), b2, 12 // b2)
        assert abs(p - Fraction(1, 2)) <= abs(other - Fraction(1, 2)), (
            "choose_bands must pick the divisor whose probability at the threshold is nearest 1/2.")


def s14():
    from lsh import verify_pairs
    sets = {"a": {1, 2, 3, 4}, "b": {1, 2, 3, 5}, "c": {1, 9, 8, 7}}
    pairs = [("a", "b"), ("a", "c")]
    assert verify_pairs(pairs, sets, Fraction(1, 2)) == [("a", "b")], (
        "Drop the false positives: keep only pairs whose exact Jaccard reaches the threshold.")
    assert verify_pairs([("a", "b")], sets, Fraction(3, 5)) == [("a", "b")], (
        "Jaccard exactly at the threshold (3/5) is kept: use >=.")
    assert verify_pairs([], sets, Fraction(1, 2)) == []


# --- clusters.py --------------------------------------------------------------

def s15():
    from clusters import UnionFind
    uf = UnionFind()
    assert uf.find("x") == "x", "An unseen id is its own set."
    uf.union("c", "b")
    uf.union("b", "a")
    assert uf.find("c") == uf.find("a") == "a", "The smaller root becomes the root."
    uf.union("d", "e")
    assert uf.find("d") != uf.find("a")
    uf.union("e", "c")
    assert len({uf.find(x) for x in "abcde"}) == 1, "Unions are transitive."


def s16():
    from clusters import clusters
    got = clusters(["d", "a", "c", "b", "e"], [("a", "b"), ("b", "c")])
    assert got == [["a", "b", "c"], ["d"], ["e"]], (
        "a~b and b~c make one cluster even though a and c were never compared; ids in no "
        "pair are clusters of one: %r" % (got,))
    assert clusters([], []) == []


def s17():
    import corpus
    from clusters import dedup
    kept, dropped = dedup(corpus.DOCS)
    assert dropped == {"d03": "d01", "d04": "d01"}, (
        "The exact copy and the near copy (Jaccard ~0.79) cluster with d01: %r" % (dropped,))
    assert kept == ["d01", "d02", "d05", "d06"], (
        "The merely similar document d05 (Jaccard ~0.02) must survive: %r" % (kept,))
    kept, dropped = dedup([("z", corpus.NEAR), ("a", corpus.BASE)])
    assert kept == ["z"] and dropped == {"a": "z"}, (
        "The survivor is the first in input order, not the smallest id: %r" % (dropped,))


# --- contamination.py ---------------------------------------------------------

def s18():
    from contamination import ngrams
    assert ngrams("a b c d", 2) == {("a", "b"), ("b", "c"), ("c", "d")}
    assert ngrams("A  B", 2) == {("a", "b")}, "Normalize first."
    assert ngrams("only three words", 8) == set(), (
        "A text shorter than n words has no n-grams (unlike shingles).")


def s19():
    import corpus
    from contamination import contaminated
    assert contaminated(corpus.DOCS, corpus.EVALS) == {"d06": ["q1"]}, (
        "d06 contains the eval question verbatim, so it shares 8-grams with q1.")
    evals = [("q1", "one two three four five six seven eight"),
             ("q2", "five six seven eight nine ten eleven twelve")]
    train = [("t", "zero one two three four five six seven eight nine ten eleven twelve"),
             ("u", "two three four five six seven eight nine")]
    assert contaminated(train, evals) == {"t": ["q1", "q2"]}, (
        "List every eval id a document overlaps, sorted; a 7-word overlap is not enough.")
    assert contaminated(train, []) == {}


# --- quality.py ---------------------------------------------------------------

def s20():
    from quality import word_stats
    stats = word_stats("ab abcd #tag ...")
    assert stats["words"] == 4
    assert stats["mean_word_length"] == Fraction(2 + 4 + 4 + 3, 4), (
        "Mean word length is total characters of the words over the word count, as a Fraction.")
    assert stats["symbol_ratio"] == Fraction(2, 4), "Count '#' and '...' per word."
    assert word_stats("") == {"words": 0, "mean_word_length": 0, "symbol_ratio": 0}, (
        "No words: zero everywhere, not a ZeroDivisionError.")


def s21():
    from quality import repeated_line_fraction
    assert repeated_line_fraction("a\nb\na\na") == Fraction(2, 4), (
        "Count lines that repeat an earlier line, over all lines.")
    assert repeated_line_fraction("a\n\n  a  \n") == Fraction(1, 2), (
        "Strip lines and ignore empty ones before comparing.")
    assert repeated_line_fraction("") == 0


def s22():
    from quality import quality_reasons
    good = " ".join(["river"] * 30 + ["valley"] * 25)
    assert quality_reasons(good) == [], "A long, plain document passes every rule."
    assert quality_reasons("short text") == ["too-short"]
    exact = " ".join(["abc"] * 60)
    assert quality_reasons(exact) == [], "Mean word length exactly 3 passes: bounds are inclusive."
    assert quality_reasons(" ".join(["ab"] * 60)) == ["word-length"]
    assert quality_reasons(" ".join(["river"] * 50)) == [], "Exactly MIN_WORDS (50) words passes."
    assert quality_reasons(" ".join(["abcdefghij"] * 60)) == [], "Mean word length exactly 10 passes."
    assert quality_reasons(" ".join(["#tag"] * 6 + ["river"] * 54)) == [], (
        "A symbol ratio of exactly 1/10 passes: only more than MAX_SYMBOL_RATIO fails.")
    assert quality_reasons(" ".join(["#tag"] * 5 + ["river"] * 55)) == [], "5/60 symbols is under 1/10."
    assert quality_reasons(" ".join(["#tag"] * 7 + ["river"] * 53)) == ["symbols"]
    lines = "\n".join(["buy now cheap pills today"] * 4 + ["river valley farm market town"] * 8)
    assert quality_reasons(lines) == ["repetition"], "10 of 12 lines repeat an earlier one."
    ok_lines = "\n".join(["same line of plain words here today"] * 4 + [
        "line number %d of a plain and ordinary page" % i for i in range(6)])
    assert quality_reasons(ok_lines) == [], "3 of 10 lines repeating is exactly the limit: keep."
    assert quality_reasons("## ## ##") == ["too-short", "word-length", "symbols"], (
        "Report every broken rule, in REASONS order.")


# --- mixture.py ---------------------------------------------------------------

def s23():
    from mixture import token_shares
    got = token_shares([("web", 60), ("code", 30), ("web", 30), ("books", 0)])
    assert got == {"web": Fraction(3, 4), "code": Fraction(1, 4), "books": 0}, (
        "Sum tokens per domain, then divide by the total: %r" % (got,))
    try:
        token_shares([("web", 0)])
    except ValueError:
        pass
    else:
        raise AssertionError("No tokens at all: raise ValueError.")


def s24():
    from mixture import allocate
    got = allocate({"a": 1, "b": 1, "c": 1}, 100)
    assert sum(got.values()) == 100, "The allocation must sum exactly to the budget: %r" % (got,)
    assert got == {"a": 34, "b": 33, "c": 33}, (
        "Floor every share, then give leftovers to the largest remainders, ties by name: %r" % (got,))
    got = allocate({"web": Fraction(1, 2), "code": Fraction(3, 10), "math": Fraction(1, 5)}, 7)
    assert got == {"web": 4, "code": 2, "math": 1}, "Remainders .5, .1, .4: web then math: %r" % (got,)
    assert allocate({"x": 3}, 10) == {"x": 10}
    try:
        allocate({"a": 0, "b": 0}, 10)
    except ValueError:
        pass
    else:
        raise AssertionError("Weights that sum to zero cannot be allocated: raise ValueError.")


def s25():
    from mixture import cap_epochs
    weights = {"web": 1, "wiki": 1, "math": 1}
    available = {"web": 1000, "wiki": 1000, "math": 10}
    got = cap_epochs(weights, available, 300, 4)
    assert got["math"] == 40, "math has 10 tokens and may repeat 4 times: cap at 40, got %r" % (got,)
    assert got == {"web": 130, "wiki": 130, "math": 40} and sum(got.values()) == 300, (
        "The excess is shared by the uncapped domains and the total stays exact: %r" % (got,))
    assert cap_epochs(weights, available, 30, 4) == {"web": 10, "wiki": 10, "math": 10}, (
        "Nothing over its cap: same as allocate().")
    assert cap_epochs({"a": 1}, {"a": 5}, 10, 2) == {"a": 10}, (
        "Caps that exactly equal the budget are enough: only fewer is an error.")
    try:
        cap_epochs({"a": 1}, {"a": 5}, 100, 2)
    except ValueError:
        pass
    else:
        raise AssertionError("Caps total 10 < budget 100: raise ValueError.")


# --- verifier.py --------------------------------------------------------------

def s26():
    from verifier import evaluate
    assert evaluate("2 + 3 * 4") == 14, "* binds tighter than +."
    assert evaluate("(2 + 3) * 4") == 20
    assert evaluate("10 - 4 - 3") == 3, "Left-associative: (10 - 4) - 3."
    assert evaluate("7 / 2") == Fraction(7, 2), "Division is exact."
    assert evaluate("-3 + 5") == 2 and evaluate("2 * -3") == -6, "Unary minus."
    for bad in ("__import__('os')", "2 +", "1 / 0", "", "(1 + 2", "3 4", "2 ** 3"):
        try:
            evaluate(bad)
        except ValueError:
            continue
        raise AssertionError("evaluate(%r) must raise ValueError; never call eval() on model "
                             "output." % bad)


def s27():
    from verifier import check_step
    assert check_step("3 * (4 + 1) = 15") is True
    assert check_step("12 / 4 = 3") is True
    assert check_step("2 + 2 = 5") is False
    assert check_step("1 / 3 + 1 / 3 = 2 / 3") is True, "Compare exact values."
    for bad in ("4 + 4", "1 = 1 = 1"):
        try:
            check_step(bad)
        except ValueError:
            continue
        raise AssertionError("%r does not have exactly one '=': raise ValueError." % bad)


def s28():
    from verifier import verify_trace
    good = {"steps": ["12 * 3 = 36", "36 + 4 = 40"], "answer": "40"}
    assert verify_trace(good) == (True, None)
    assert verify_trace({"steps": [], "answer": "1"}) == (False, "no-steps")
    assert verify_trace({"steps": ["12 * 3 = 35", "35 + 5 = 40"], "answer": "40"}) == (
        False, "wrong-step"), "A wrong step that reaches the right answer is still rejected."
    assert verify_trace({"steps": ["12 * 3 = 36"], "answer": "40"}) == (False, "wrong-answer")
    assert verify_trace({"steps": ["twelve = 12"], "answer": "12"}) == (False, "malformed"), (
        "A step that cannot be parsed is malformed, not an exception.")
    assert verify_trace({"steps": ["2 + 2 = 4"], "answer": "8 / 2"}) == (True, None), (
        "Compare the answer's value with the last right-hand side's value.")


def s29():
    from verifier import run_batch
    traces = [
        {"id": "t1", "question": "What is 2+2?", "steps": ["2 + 2 = 4"], "answer": "4"},
        {"id": "t2", "question": "What is 3*3?", "steps": ["3 * 3 = 6"], "answer": "6"},
        {"id": "t3", "question": "  WHAT is 5+5? ", "steps": ["5 + 5 = 10"], "answer": "10"},
        {"id": "t4", "question": "What is 7-1?", "steps": ["7 - 1 = 6"], "answer": "6"},
    ]
    got = run_batch(traces, ["what is 5+5?"])
    assert got["accepted"] == ["t1", "t4"], got
    assert got["rejected"] == {"t2": "wrong-step", "t3": "contaminated"}, (
        "Check contamination (normalized question in the eval set) before verifying: %r"
        % (got["rejected"],))
    assert got["rate"] == Fraction(1, 2), "Rejection rate is rejected over all traces."
    assert run_batch([], []) == {"accepted": [], "rejected": {}, "rate": 0}


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
          s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29]
