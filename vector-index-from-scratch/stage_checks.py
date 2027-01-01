"""One check per stage. Reading this file gives the answers away: try the stage first.

A check may use what earlier stages built, but it judges only the function its own stage
names. Expected values are written out here, or computed here without your code.
"""

import math
import random

import world


# --- helpers, written without your code -------------------------------------------

def _near(got, want, what, tol=1e-9):
    assert isinstance(got, (int, float)) and not isinstance(got, bool), f"{what}: return a number; got {got!r}"
    assert math.isclose(got, want, rel_tol=tol, abs_tol=tol), f"{what} should be {want:.6g}; got {got:.6g}"


def _vec_near(got, want, what, tol=1e-9):
    assert got is not None and len(got) == len(want), f"{what}: want {len(want)} numbers; got {got!r}"
    assert all(math.isclose(a, b, rel_tol=tol, abs_tol=tol) for a, b in zip(got, want)), (
        f"{what} should be {tuple(round(x, 6) for x in want)}; got {tuple(round(x, 6) for x in got)}")


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _keys(rows):
    assert isinstance(rows, list), f"return a list of (key, score) rows; got {type(rows).__name__}"
    for row in rows:
        assert isinstance(row, tuple) and len(row) == 2, f"each row is a (key, score) pair; got {row!r}"
    return [key for key, _ in rows]


def _exact(query, vectors, k, score=_dot):
    rows = [(key, score(query, v)) for key, v in vectors.items()]
    rows.sort(key=lambda r: -r[1])
    return rows[:k]


def _close1(a, b):
    """A score for 1-number vectors: closeness on a line."""
    return -abs(a[0] - b[0])


def _graph(M, points, edges):
    """A hand-made graph: points {key: number}, edges [(a, b, layer)] both ways."""
    from hnsw import new_graph
    g = new_graph(M)
    for key, x in points.items():
        g["vectors"][key] = (float(x),)
        g["levels"][key] = 0
    for a, b, layer in edges:
        g["links"].setdefault((a, layer), set()).add(b)
        g["links"].setdefault((b, layer), set()).add(a)
        for key in (a, b):
            g["levels"][key] = max(g["levels"][key], layer)
    return g


def _refuses(exc, what, call):
    try:
        call()
    except exc:
        return
    except Exception as other:  # noqa: BLE001
        raise AssertionError(f"{what}: raise {exc.__name__}, not {type(other).__name__}: {other}")
    raise AssertionError(f"{what}: raise {exc.__name__}")


class _Rng:
    """A pretend random.Random: randrange returns `first`, random() returns the us in turn."""

    def __init__(self, first, us):
        self.first, self.us, self.asked = first, list(us), []

    def randrange(self, n):
        self.asked.append(("randrange", n))
        return self.first

    def random(self):
        self.asked.append(("random",))
        assert self.us, "random() was called more often than one draw per new centroid"
        return self.us.pop(0)


def _corpus(n, dim, groups, seed):
    return world.corpus(n, dim, groups, seed)


# --- exact.py -----------------------------------------------------------------------

def s01():
    from exact import dot
    _near(dot((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)), 32.0, "(1, 2, 3) . (4, 5, 6)")
    _near(dot((2.0, -1.0), (0.5, 4.0)), -3.0, "(2, -1) . (0.5, 4)")
    _refuses(ValueError, "Vectors of 2 and 3 numbers cannot be multiplied (zip would quietly "
             "drop the third number)", lambda: dot((1.0, 0.0), (1.0, 0.0, 5.0)))


def s02():
    from exact import normalize
    _vec_near(normalize((3.0, 4.0)), (0.6, 0.8), "(3, 4) has length 5, so")
    _vec_near(normalize((0.0, -2.0, 0.0)), (0.0, -1.0, 0.0), "(0, -2, 0) scaled to length 1")
    try:
        got = normalize((0.0, 0.0))
    except ZeroDivisionError:
        raise AssertionError("A zero vector has length 0: return it unchanged instead of dividing by 0")
    _vec_near(got, (0.0, 0.0), "A zero vector has no direction; it stays zero, with no division by zero")
    a, b = normalize((10.0, 0.0)), normalize((1.0, 1.0))
    _near(_dot(a, b), 1 / math.sqrt(2), "The dot product of two normalized vectors is their cosine")


def s03():
    from exact import scan
    vs = {"a": (1.0, 0.0), "b": (0.0, 1.0), "c": (0.6, 0.8)}
    got = scan((1.0, 0.0), vs, 2, _dot)
    assert _keys(got) == ["a", "c"], f"The 2 best by score, best first: a (1.0), then c (0.6); got {got}"
    _near(got[1][1], 0.6, "The score of c")
    assert _keys(scan((1.0, 0.0), vs, 9, _dot)) == ["a", "c", "b"], (
        "k larger than the number of vectors returns them all, once each")
    assert scan((1.0, 0.0), vs, 0, _dot) == [], "k = 0 returns no rows"
    ties = {"z": (1.0, 0.0), "m": (0.0, 1.0), "a": (1.0, 0.0)}
    got = _keys(scan((1.0, 0.0), ties, 2, _dot))
    assert got == ["z", "a"], (
        f"z and a tie at 1.0; z was added first, so z comes first (insertion order, not the "
        f"alphabet); got {got}")
    far = lambda q, v: -_sq(q, v)
    got = _keys(scan((2.0, 0.0), {"long": (3.0, 0.0), "near": (1.9, 0.1)}, 1, far))
    assert got == ["near"], (
        f"With the score given (minus the squared distance), 'near' wins; got {got}. Use the "
        "score function you were given, not the dot product")


def s04():
    from exact import recall_at_k
    _near(recall_at_k(["a", "b"], ["a", "x"], 1), 0.5, "Two relevant, one found in the top 1: 1 / 2, not 1 / k")
    _near(recall_at_k(["a"], ["b", "a", "c"], 5), 1.0, (
        "One relevant key, found in the top 5: recall is 1.0. Dividing by k would give 0.2"))
    _near(recall_at_k(["a", "b", "c"], ["x", "a", "b", "c"], 2), 1 / 3,
          "Only the first k = 2 retrieved count: x and a, so 1 of 3")
    _near(recall_at_k(["a", "b"], ["a", "a"], 2), 0.5, "a found twice is still one relevant key found")
    _near(recall_at_k([], ["a"], 3), 1.0, "With nothing relevant, nothing was missed")


def s05():
    from exact import mean_recall
    table = {"q1": [("a", 0.9), ("b", 0.8)], "q2": [("x", 0.9), ("c", 0.7), ("d", 0.1)]}
    asked = []

    def search(q, k):
        asked.append(k)
        return table[q]
    got = mean_recall(search, ["q1", "q2"], [["a"], ["c", "d"]], 1)
    assert asked and set(asked) == {1}, f"Call search(query, k) with the k you were given; it got {asked}"
    _near(got, 0.5, "q1 finds a at rank 1 (recall 1), q2 finds nothing in its top 1 (0): the mean")
    _near(mean_recall(search, ["q2", "q1"], [["c", "a"], ["b"]], 3), 0.75,
          "gold[i] belongs to queries[i]: q2 finds c of c and a (0.5), q1 finds b (1.0); the mean")


def s06():
    from exact import exact_gold
    vs = {"a": (1.0, 0.0), "b": (0.0, 1.0), "c": (0.7, 0.7)}
    got = exact_gold(vs, [(1.0, 0.0), (0.0, 1.0)], 2, _dot)
    assert got == [["a", "c"], ["b", "c"]], (
        f"One list of keys per query, the exact top 2 (keys only, no scores); got {got!r}")
    far = lambda q, v: -_sq(q, v)
    got = exact_gold({"a": (1.0, 0.0), "big": (3.0, 0.0)}, [(1.1, 0.0)], 1, far)
    assert got == [["a"]], f"Use the score you were given: nearest to (1.1, 0) is a, not big; got {got!r}"


# --- measure.py ---------------------------------------------------------------------

def s07():
    from measure import work_per_query
    counted = world.Counted(_dot)
    vs = {f"k{i}": (float(i), 1.0) for i in range(5)}
    counted.calls = 7                               # left over from something else
    search = lambda q, k: _exact(q, vs, k, counted)
    got = work_per_query(search, [(1.0, 0.0)] * 3, 2, counted)
    assert got != (7 + 15) / 3, "Start from zero: set counted.calls to 0 first; 7 calls were already there"
    assert got != 15, "That is the total: divide by the number of queries"
    _near(got, 5.0, "An exact scan of 5 vectors, 3 queries: calls per query")
    seen = []

    def uneven(q, k):
        seen.append(k)
        for _ in range(q):
            counted((0.0,), (0.0,))
    _near(work_per_query(uneven, [1, 2, 6], 4, counted), 3.0, "1, 2 and 6 calls: the mean")
    assert seen == [4, 4, 4], f"Call search(query, k) once per query, with k; got k values {seen}"


def s08():
    from measure import timed
    clock = world.Clock()
    clock.tick(100.0)
    calls = []

    def fn():
        calls.append(1)
        clock.tick(2.5)
        return "result"
    got = timed(fn, clock)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (result, seconds); got {got!r}"
    assert len(calls) == 1, f"Call fn once; it was called {len(calls)} times"
    assert got[0] == "result", f"The first item is what fn returned; got {got[0]!r}"
    assert got[1] != 0, "0 seconds: read the clock before fn runs, and again after"
    _near(got[1], 2.5, "fn took 2.5 seconds on the clock")


def s09():
    from measure import median_latency
    clock = world.Clock()
    costs = {"a": 0.1, "b": 5.0, "c": 0.2}
    asked = []

    def search(q, k):
        asked.append(k)
        clock.tick(costs[q])
    got = median_latency(search, ["a", "b", "c"], 7, clock)
    assert got != (0.1 + 5.0 + 0.2) / 3, "That is the mean: one slow query moved it. Take the median"
    _near(got, 0.2, "The median of 0.1, 5.0 and 0.2 seconds")
    assert set(asked) == {7}, f"Call search(query, k) with k; got {asked}"
    costs.update(d=10.0)
    _near(median_latency(search, ["a", "c", "b", "d"], 1, clock), 2.6,
          "Four queries: the median is the mean of the middle two, 0.2 and 5.0")


# --- kmeans.py ----------------------------------------------------------------------

def s10():
    from kmeans import squared_l2
    _near(squared_l2((1.0, 2.0), (4.0, 6.0)), 25.0, "(1, 2) to (4, 6): 3 squared plus 4 squared, with no root")
    _near(squared_l2((0.5, -1.0, 2.0), (0.5, 1.0, 0.0)), 8.0, "(0.5, -1, 2) to (0.5, 1, 0)")


def s11():
    from kmeans import nearest
    cs = [(3.0, 0.0), (1.0, 1.0), (0.0, 2.0), (-1.0, -1.0)]
    got = nearest((0.0, 0.0), cs)
    assert got != 3, "Centroids 1 and 3 are equally near (squared distance 2): the lowest index wins"
    assert got == 1, f"(0, 0) is nearest to centroid 1 (and 3, a tie); got {got!r}"
    got = nearest((1.0, 0.0), [(3.0, 0.0), (1.2, 0.0)])
    assert got == 1, (
        f"(1, 0) is 0.2 from (1.2, 0) and 2 from (3, 0): nearest by distance is 1; got {got!r}. "
        "The largest dot product is not the nearest point")
    assert nearest((9.0, 9.0), [(0.0, 0.0)]) == 0, "One centroid is always the nearest"


def s12():
    from kmeans import update
    vectors = [(0.0, 0.0), (2.0, 0.0), (5.0, 5.0), (1.0, 3.0)]
    got = update(vectors, [0, 0, 2, 0], [(9.0, 9.0), (7.0, 7.0), (1.0, 1.0)])
    assert isinstance(got, list) and len(got) == 3, f"One centroid per old centroid, 3; got {got!r}"
    _vec_near(got[0], (1.0, 1.0), "Centroid 0 is the mean of (0, 0), (2, 0) and (1, 3)")
    _vec_near(got[1], (7.0, 7.0), "No vector has label 1: centroid 1 keeps its old place, (7, 7)")
    _vec_near(got[2], (5.0, 5.0), "Centroid 2 has one vector, (5, 5)")


def s13():
    from kmeans import weighted_pick
    assert weighted_pick([1.0, 0.0, 3.0], 0.0) == 0, "u = 0 picks the first index with a weight above 0"
    assert weighted_pick([0.0, 3.0], 0.0) == 1, "A weight of 0 is never picked: the running total must pass u * total"
    assert weighted_pick([1.0, 0.0, 3.0], 0.25) == 2, (
        "u * total = 1: the running total 1 does not pass 1, the 0 weight adds nothing, then 4 does: index 2")
    assert weighted_pick([2.0, 2.0], 0.5) == 1, (
        "The weights are not shares: compare the running total with u * sum(weights) = 2, not with u")
    assert weighted_pick([2.0, 2.0, 4.0], 0.999) == 2, "u near 1 picks the last"


def s14():
    from kmeans import plus_plus
    vectors = [(0.0,), (1.0,), (2.0,), (10.0,), (11.0,)]
    rng = _Rng(2, [0.5, 0.99])
    got = plus_plus(vectors, 3, rng)
    assert rng.asked[0] == ("randrange", 5), f"The first centroid: rng.randrange(len(vectors)); asked {rng.asked[:1]}"
    assert isinstance(got, list) and len(got) == 3, f"Return a list of 3 centroids; got {got!r}"
    _vec_near(got[0], (2.0,), "randrange gave 2, so the first centroid is vectors[2]")
    assert tuple(got[1]) != (10.0,), (
        "Weights are the SQUARED distance to the nearest chosen centroid (4, 1, 0, 64, 81); with the "
        "plain distance 11 is drawn less often")
    _vec_near(got[1], (11.0,), "Squared distances to (2,): 4, 1, 0, 64, 81; u = 0.5 of 150 falls on index 4")
    _vec_near(got[2], (10.0,), (
        "Now each vector's weight is its squared distance to the NEAREST chosen one, (2,) or (11,): "
        "4, 1, 0, 1, 0; u = 0.99 falls on index 3"))
    one = plus_plus(vectors, 1, _Rng(4, []))
    assert [tuple(c) for c in one] == [(11.0,)], f"k = 1 is only the first pick; got {one!r}"


def s15():
    from kmeans import kmeans, nearest, plus_plus
    groups = [[(10.0 + i * 0.1, 0.0) for i in range(4)], [(0.0, 10.0 + i * 0.1) for i in range(4)],
              [(-10.0, -10.0 + i * 0.1) for i in range(4)]]
    vectors = [v for g in groups for v in g]
    centroids, labels = kmeans(vectors, 3, seed=5)
    assert len(centroids) == 3 and len(labels) == len(vectors), (
        f"3 centroids and one label per vector; got {len(centroids)} and {len(labels)}")
    for g in range(3):
        assert len(set(labels[4 * g:4 * g + 4])) == 1, f"Group {g} is far from the others; it must be one cluster: {labels}"
    for j, c in enumerate(centroids):
        members = [v for v, lab in zip(vectors, labels) if lab == j]
        _vec_near(c, tuple(sum(xs) / len(members) for xs in zip(*members)),
                  f"When it stops, centroid {j} is the mean of its vectors")
    assert all(nearest(v, centroids) == lab for v, lab in zip(vectors, labels)), (
        "When it stops, every vector's label is its nearest centroid: iterate until nothing changes")
    assert kmeans(vectors, 3, seed=5) == (centroids, labels), "The same seed gives the same partition"
    start, lab0 = kmeans(vectors, 3, seed=9, iters=0)
    want = plus_plus(vectors, 3, random.Random(9))
    assert [tuple(c) for c in start] == [tuple(c) for c in want], (
        "With iters = 0 nothing moves: the centroids are plus_plus(vectors, k, random.Random(seed))")
    assert lab0 == [nearest(v, want) for v in vectors], "With iters = 0 the labels are the nearest start centroids"
    four = [(0.0, 0.0), (0.0, 1.0), (5.0, 0.0), (5.0, 1.0), (9.0, 0.0), (9.0, 1.0), (2.0, 8.0), (3.0, 8.0)]
    results = {repr(kmeans(four, 3, seed=s)) for s in range(8)}
    assert len(results) > 1, "Seeds 0 to 7 all gave one partition: is the seed used?"
    for bad in (0, len(four) + 1):
        _refuses(ValueError, f"k = {bad} clusters of {len(four)} vectors", lambda: kmeans(four, bad, seed=0))


# --- ivf.py -------------------------------------------------------------------------

def s16():
    from ivf import build_ivf
    from kmeans import kmeans
    vs = _corpus(60, 4, 3, seed=8)
    ivf = build_ivf(vs, 4, seed=3)
    assert set(ivf) >= {"centroids", "lists"}, f"Return a dict with centroids and lists; got keys {set(ivf)}"
    want_c, want_l = kmeans(list(vs.values()), 4, 3)
    assert [tuple(c) for c in ivf["centroids"]] == [tuple(c) for c in want_c], (
        "The centroids are kmeans(the vectors in insertion order, nlist, seed)[0]")
    lists = ivf["lists"]
    assert len(lists) == 4, f"One list per centroid; got {len(lists)}"
    flat = [key for lst in lists for key in lst]
    assert all(isinstance(key, str) for key in flat), "The lists hold keys, not vectors"
    assert sorted(flat) == sorted(vs), "Every key is in exactly one list"
    keys = list(vs)
    for j, lst in enumerate(lists):
        want = [key for key, lab in zip(keys, want_l) if lab == j]
        assert lst == want, f"List {j} holds the keys labelled {j}, in insertion order; got {lst[:5]}... want {want[:5]}..."


def s17():
    from ivf import probe
    ivf = {"centroids": [(0.0, 0.0), (10.0, 0.0), (1.0, 0.0), (5.0, 5.0)], "lists": [[], [], [], []]}
    got = probe(ivf, (2.0, 0.0), 2)
    assert got != [0, 1], "The first 2 lists by number: open the 2 whose centroids are NEAREST the query"
    assert list(got) == [2, 0], f"(2, 0) is nearest to centroid 2 (1 away), then 0 (2 away); got {got!r}"
    assert list(probe(ivf, (2.0, 0.0), 9)) == [2, 0, 3, 1], "nprobe above the number of lists opens all of them, nearest first"
    assert list(probe(ivf, (0.5, 0.0), 1)) == [0], "(0.5, 0) is as near to 0 as to 2: the lower number wins"
    assert list(probe(ivf, (9.0, 1.0), 1)) == [1], "(9, 1) is nearest to centroid 1"
    _refuses(ValueError, "nprobe = 0 opens no list", lambda: probe(ivf, (0.0, 0.0), 0))


def s18():
    from ivf import ivf_search
    vs = {"a": (1.0, 0.0), "b": (0.9, 0.1), "c": (0.95, 0.0), "d": (0.0, 1.0), "e": (0.1, 0.9)}
    ivf = {"centroids": [(1.0, 0.0), (0.9, 0.5), (0.0, 1.0)], "lists": [["a", "b"], ["c"], ["d", "e"]]}
    counted = world.Counted(_dot)
    got = ivf_search(ivf, vs, (1.0, 0.0), 2, 1, counted)
    assert counted.calls == 2, f"nprobe = 1 opens list 0 only (2 vectors): 2 scores; you scored {counted.calls}"
    assert _keys(got) == ["a", "b"], f"In list 0, a then b; got {got}"
    got = ivf_search(ivf, vs, (1.0, 0.0), 3, 2, _dot)
    assert _keys(got) != ["a", "b", "c"], (
        "One ranking over both lists: c (0.95) beats b (0.9). Each list's rows one after the other is wrong")
    assert _keys(got) == ["a", "c", "b"], f"Lists 0 and 1, ranked together: a, c, b; got {_keys(got)}"
    got = ivf_search(ivf, vs, (0.0, 1.0), 1, 1, _dot)
    assert _keys(got) == ["d"], f"(0, 1) opens list 2, the nearest, not list 0; got {_keys(got)}"
    far = lambda q, v: -_sq(q, v)
    got = ivf_search(ivf, vs, (0.9, 0.12), 1, 3, far)
    assert _keys(got) == ["b"], f"Score with the function you were given; got {_keys(got)}"


def s19():
    from ivf import ivf_bytes
    ivf = {"centroids": [(0.0,) * 8, (1.0,) * 8], "lists": [["a", "b", "c"], ["d"]]}
    got = ivf_bytes(ivf, 8)
    assert got != 32 + 4, "Add each vector's share of the centroids: 2 centroids of 8 floats, over 4 vectors"
    assert got != 64 + 4 + 32, "Four bytes a float (float32), not eight"
    _near(got, 32 + 4 + 16, "8 floats (32 bytes) + an id (4) + 64 bytes of centroids / 4 vectors")
    ivf = {"centroids": [(0.0,) * 2], "lists": [["a", "b"]]}
    _near(ivf_bytes(ivf, 2), 8 + 4 + 4, "2 floats (8) + an id (4) + 8 bytes of centroid / 2 vectors")


# --- tune.py ------------------------------------------------------------------------

def _dial():
    """A search whose dial s finds the first s of 4 gold keys and does s * 10 scores."""
    counted = world.Counted(_dot)

    def make_search(s):
        def search(q, k):
            for _ in range(s * 10):
                counted((0.0,), (0.0,))
            found = ["g1", "g2", "g3", "g4"][:s] if q == "easy" else ["g1", "x", "x", "x"][:s]
            return [(key, 1.0) for key in found + ["y"] * 4][:k]
        return search
    return make_search, counted


def s20():
    from tune import frontier
    make_search, counted = _dial()
    gold = [["g1", "g2", "g3", "g4"]]
    rows = frontier(make_search, [4, 1, 2], ["easy", "easy"], gold * 2, 4, counted)
    assert [r.get("setting") for r in rows] == [4, 1, 2], f"One row per setting, in the order given; got {rows}"
    for r, (s, recall) in zip(rows, [(4, 1.0), (1, 0.25), (2, 0.5)]):
        _near(r["recall"], recall, f"Setting {s} finds {s} of the 4 gold keys: recall")
        _near(r["work"], s * 10.0, f"Setting {s} scores {s * 10} times per query: work")


def s21():
    from tune import smallest_setting
    rows = [{"setting": 8, "recall": 0.99}, {"setting": 2, "recall": 0.8}, {"setting": 4, "recall": 0.95}]
    got = smallest_setting(rows, 0.9)
    assert got != 8, "8 is the first row that reaches 0.9, not the smallest setting that does"
    assert got == 4, f"4 and 8 reach 0.9; the smallest is 4; got {got!r}"
    assert smallest_setting(rows, 0.95) == 4, "0.95 reaches a target of 0.95: reaching counts"
    assert smallest_setting(rows, 0.5) == 2, "All reach 0.5: the smallest, 2"
    _refuses(ValueError, "No setting reaches 0.999: do not return the largest and call it tuned",
             lambda: smallest_setting(rows, 0.999))


def s22():
    from tune import tune_and_report
    make_search, counted = _dial()
    gold = [["g1", "g2", "g3", "g4"]]
    try:
        out = tune_and_report(make_search, [1, 2, 3, 4], (["easy"], gold), (["hard"], gold), 4, 0.5, counted)
    except ValueError as exc:
        raise AssertionError(f"No setting reaches 0.5 on the held-out queries ({exc}), but setting 2 does on the "
                             "tune queries: choose on the tune set")
    assert isinstance(out, dict), f"Return a dict; got {out!r}"
    assert out.get("setting") == 2, (
        f"On the tune queries, setting 2 is the smallest to reach 0.5 (it finds 2 of 4); got {out.get('setting')!r}. "
        "Choose on the tune set, never on the held-out set")
    _near(out["tune_recall"], 0.5, "tune_recall: setting 2 on the tune queries")
    _near(out["held_out_recall"], 0.25, "held_out_recall: setting 2 on the held-out queries finds only g1")


# --- hnsw.py ------------------------------------------------------------------------

def s23():
    from hnsw import draw_level
    assert draw_level(1.0, 4) == 0, "u = 1: -ln(1) is 0, level 0"
    assert draw_level(0.3, 4) == 0, "-ln(0.3) / ln(4) is 0.87: round DOWN, level 0"
    assert draw_level(0.06, 4) == 2, "-ln(0.06) / ln(4) is 2.03: level 2"
    assert draw_level(0.2, 2) == 2, "-ln(0.2) / ln(2) is 2.32: level 2"
    assert draw_level(0.2, 16) == 0, "-ln(0.2) / ln(16) is 0.58: level 0"
    us = [(i + 0.5) / 1000 for i in range(1000)]
    share = sum(draw_level(u, 5) >= 1 for u in us) / len(us)
    _near(share, 0.2, "With M = 5, the share of levels >= 1 is 1 / M", tol=0.01)
    _refuses(ValueError, "M = 1: ln(1) = 0, there is no such level distribution", lambda: draw_level(0.5, 1))


def s24():
    from hnsw import connect, new_graph
    g = new_graph(4)
    connect(g, "a", ["b", "c"], 0)
    links = g["links"]
    assert links.get(("a", 0)) == {"b", "c"}, f"a is linked to b and c in layer 0; links[('a', 0)] = {links.get(('a', 0))}"
    assert links.get(("b", 0)) == {"a"} and links.get(("c", 0)) == {"a"}, (
        "Links go both ways: b and c are linked back to a. A one-way link lets the walk in and not out")
    connect(g, "a", ["d"], 0)
    assert links[("a", 0)] == {"b", "c", "d"}, f"A second connect adds to a's links; got {links[('a', 0)]}"
    connect(g, "b", ["d"], 1)
    assert links.get(("b", 1)) == {"d"} and links.get(("d", 1)) == {"b"}, "Layer 1 has its own links"
    assert links[("b", 0)] == {"a"}, "A link in layer 1 does not touch layer 0"


def s25():
    from hnsw import prune
    g = _graph(2, {"n": 0, "a": 1, "b": 5, "c": 2, "d": 9, "x": 4},
               [("n", "a", 0), ("n", "b", 0), ("n", "c", 0), ("n", "d", 0), ("b", "x", 0), ("n", "d", 1)])
    prune(g, "n", 0, 2, _close1)
    links = g["links"]
    assert links[("n", 0)] == {"a", "c"}, f"n keeps its 2 closest, a (1 away) and c (2 away); got {links[('n', 0)]}"
    assert "n" not in links[("b", 0)] and "n" not in links[("d", 0)], (
        "b and d were dropped by n: remove their links to n too, or the graph is no longer undirected")
    assert links[("b", 0)] == {"x"}, "b's other links stay"
    assert links[("n", 1)] == {"d"}, "Layer 1 is not touched"
    before = {k: set(v) for k, v in links.items()}
    prune(g, "n", 0, 2, _close1)
    assert {k: set(v) for k, v in links.items()} == before, "At the cap already: nothing changes"


def s26():
    from hnsw import greedy
    g = _graph(2, {"s": 0, "x": 1, "y": 3, "z": 5},
               [("s", "x", 0), ("s", "y", 0), ("y", "z", 0), ("s", "y", 1)])
    got = greedy(g, (9.0,), "s", 0, _close1)
    assert got != "x", "From s, x (1) and y (3) both improve; move to the BEST neighbour, y, not the first"
    assert got != "y", "From y, z (5) is closer to 9 still: keep moving while a neighbour improves"
    assert got == "z", f"s -> y -> z, then nothing is closer to 9; got {got!r}"
    assert greedy(g, (9.0,), "s", 1, _close1) == "y", "In layer 1 only s - y exists: stop at y"
    assert greedy(g, (-3.0,), "s", 0, _close1) == "s", "No neighbour of s is closer to -3: stay at s"


def s27():
    from hnsw import visit
    g = _graph(2, {"n": 0, "a": 1, "b": 4, "c": 2}, [("n", "a", 0), ("n", "b", 0), ("n", "c", 1)])
    seen = {"n", "b"}
    got = visit(g, (2.0,), "n", 0, seen, _close1)
    assert got == [(-1.0, "a")], f"Only a is new (b was seen, c is in layer 1): [(score, key)]; got {got!r}"
    assert seen == {"n", "b", "a"}, f"Add what you visit to seen, or the walk scores it again; seen = {seen}"
    assert visit(g, (2.0,), "n", 0, seen, _close1) == [], "Everything is seen now: nothing to visit"


def s28():
    from hnsw import search_layer
    # a(5) is the entry. b(4) is worse than a, but it leads to c(9).
    g = _graph(2, {"a": 5, "b": 4, "c": 9, "d": 3}, [("a", "b", 0), ("b", "c", 0), ("b", "d", 0)])
    got = search_layer(g, (10.0,), ["a"], 1, 0, _close1)
    assert _keys(got) == ["a"], f"ef = 1: the pool holds one node; a has no better neighbour; got {got}"
    got = search_layer(g, (10.0,), ["a"], 3, 0, _close1)
    assert "c" in _keys(got), (
        "ef = 3: b is worse than a, but the pool is not full, so b goes in and is explored; it leads to c")
    assert len(got) == 3, f"Return the ef best rows the walk saw, not only where it stopped; got {got}"
    assert _keys(got) == ["c", "a", "b"], f"Best first: c (9), a (5), b (4); got {_keys(got)}"
    _near(got[0][1], -1.0, "The score of c")
    chain = {f"n{i}": 50 - i for i in range(8)}
    g = _graph(2, chain, [(f"n{i}", f"n{i + 1}", 0) for i in range(7)])
    counted = world.Counted(_close1)
    got = search_layer(g, (60.0,), ["n0"], 2, 0, counted)
    assert _keys(got) == ["n0", "n1"], f"Each node down the chain is worse; got {got}"
    assert counted.calls == 3, (
        f"n0, n1, then n2 is worse than the worst in a full pool: stop. 3 scores; you did {counted.calls}. "
        "A node that does not enter the pool is not explored")
    up = _graph(2, {f"n{i}": 50 + i for i in range(6)}, [(f"n{i}", f"n{i + 1}", 0) for i in range(5)])
    got = search_layer(up, (60.0,), ["n0"], 2, 0, _close1)
    assert _keys(got) == ["n5", "n4"], (
        f"Each node up the chain is better: the pool of 2 ends as n5, n4. Trim the pool to ef when a better "
        f"node joins; got {_keys(got)}")
    g = _graph(2, {"e": 50, "a": 49, "b": 51, "c": 10}, [("e", "a", 0), ("e", "b", 0), ("a", "c", 0)])
    counted = world.Counted(_close1)
    got = search_layer(g, (60.0,), ["e"], 2, 0, counted)
    assert _keys(got) == ["b", "e"], f"The 2 best: b, e; got {_keys(got)}"
    assert counted.calls == 3, (
        f"a joined the to-do list while the pool was not full, but when its turn comes it is worse than "
        f"the pool's worst (e): stop there, without scoring its neighbour c. 3 scores; you did {counted.calls}")


def s29():
    from hnsw import link_layer
    pts = {"k": 0.2, "a": 1, "b": 2, "c": 4, "z": 20}
    g = _graph(1, pts, [("a", "b", 0), ("b", "c", 0), ("c", "z", 0), ("a", "b", 1), ("b", "c", 1)])
    got = link_layer(g, "k", ["c"], 1, 4, _close1)
    assert list(got) == ["a"], f"Layer 1 keeps M = 1 link: the closest to k, a; got {got!r}"
    assert g["links"].get(("k", 1)) == {"a"} and "k" in g["links"][("a", 1)], "k and a are linked, both ways"
    got = link_layer(g, "k", ["c"], 0, 4, _close1)
    assert list(got) == ["a", "b"], f"Layer 0 keeps 2 * M = 2 links, best first: a, b; got {got!r}"
    assert g["links"][("k", 0)] == {"a", "b"}, f"k is linked to a and b in layer 0; got {g['links'][('k', 0)]}"
    assert "k" in g["links"][("a", 0)] and "k" in g["links"][("b", 0)], "Both ways"
    assert g["links"][("b", 0)] == {"a", "k"}, (
        f"b now has 3 links (a, c, k) and the cap is 2: prune it to its 2 closest, a and k; got {g['links'][('b', 0)]}")
    assert "b" not in g["links"][("c", 0)], "The link b - c was pruned away from both ends"


def s30():
    from hnsw import insert, new_graph
    g = new_graph(2)
    insert(g, "a", (0.0,), 0, 8, _close1)
    assert g["entry"] == "a" and g["vectors"].get("a") == (0.0,), "The first node is the entry point"
    assert not any(g["links"].values()), "The first node has nobody to link to"
    insert(g, "b", (1.0,), 1, 8, _close1)
    assert g["entry"] == "b", "b is at level 1, above the entry's level 0: b is the new entry"
    assert g["levels"] == {"a": 0, "b": 1}, f"Keep each node's level; got {g['levels']}"
    assert g["links"].get(("b", 0)) == {"a"} and g["links"].get(("a", 0)) == {"b"}, "b is linked to a in layer 0"
    assert not g["links"].get(("b", 1)), "In layer 1, b is alone"
    insert(g, "c", (3.0,), 0, 8, _close1)
    assert g["entry"] == "b", "c is at level 0: the entry stays b"
    assert not g["links"].get(("c", 1)) and "c" not in g["links"].get(("b", 1), set()), (
        "c is at level 0: it gets links in layer 0 only")
    assert g["links"].get(("c", 0)) == {"a", "b"}, f"c is linked to a and b in layer 0; got {g['links'].get(('c', 0))}"
    insert(g, "d", (2.5,), 2, 8, _close1)
    assert g["entry"] == "d", "d is at level 2, above the top: d is the new entry"
    assert g["links"].get(("d", 1)) == {"b"}, f"In layer 1, d links to b, the one node there; got {g['links'].get(('d', 1))}"
    assert "c" in g["links"].get(("d", 0), set()), "In layer 0, d links to its nearest, c"
    insert(g, "e", (7.0,), 2, 8, _close1)
    assert g["entry"] == "d", "e is at level 2, the same as the top: the entry stays d"
    assert g["links"].get(("e", 2)) == {"d"}, "In layer 2, e links to d"


def _connected(graph):
    start = graph["entry"]
    seen, todo = {start}, [start]
    while todo:
        for j in graph["links"].get((todo.pop(), 0), ()):
            if j not in seen:
                seen.add(j)
                todo.append(j)
    return len(seen)


def s31():
    from hnsw import build_hnsw, draw_level
    vs = _corpus(150, 8, 5, seed=4)
    g = build_hnsw(vs, 6, 11, _dot)
    rng = random.Random(11)
    want = {key: draw_level(1.0 - rng.random(), 6) for key in vs}
    assert g["levels"] == want, (
        "Levels: draw_level(1.0 - rng.random(), M) for each key in order, with rng = random.Random(seed)")
    assert list(g["vectors"]) == list(vs), "Insert every vector, in insertion order"
    assert g["levels"][g["entry"]] == max(want.values()), "The entry point is at the top level"
    for (key, layer), others in g["links"].items():
        cap = 12 if layer == 0 else 6
        assert len(others) <= cap, f"{key} has {len(others)} links in layer {layer}; the cap is {cap}"
        for j in others:
            assert key in g["links"].get((j, layer), ()), f"{key} -> {j} in layer {layer} has no way back"
    assert _connected(g) == len(vs), "Layer 0 must connect every node to the entry point"
    again = build_hnsw(vs, 6, 11, _dot)
    assert again["links"] == g["links"], "The same seed builds the same graph"
    other = build_hnsw(vs, 6, 12, _dot)
    assert other["levels"] != g["levels"], "Another seed draws other levels: is the seed used?"


def s32():
    from hnsw import build_hnsw, hnsw_search
    vs = _corpus(300, 12, 12, seed=3)
    g = build_hnsw(vs, 6, 0, _dot, 24)
    qs = world.queries(25, 12, 12, seed=3)
    for q in qs[:4]:
        got = hnsw_search(g, q, 5, 300, _dot)
        assert _keys(got) == _keys(_exact(q, vs, 5)), "ef = every node: the answer is the exact top 5"
    got = hnsw_search(g, qs[0], 4, 20, _dot)
    assert len(got) == 4, f"Return k = 4 rows, not ef = 20; got {len(got)}"
    _refuses(ValueError, "ef = 3 is a pool narrower than k = 5", lambda: hnsw_search(g, qs[0], 5, 3, _dot))

    def recall(ef):
        return sum(len(set(_keys(hnsw_search(g, q, 10, ef, _dot))) & set(_keys(_exact(q, vs, 10)))) / 10
                   for q in qs) / len(qs)
    low, high = recall(10), recall(80)
    assert low < high, f"A wider pool finds more: recall at ef 10 is {low:.2f}, at ef 80 {high:.2f}"
    assert high >= 0.95, f"At ef = 80 recall@10 should be at least 0.95; got {high:.2f}"
    from hnsw import new_graph
    assert hnsw_search(new_graph(4), qs[0], 3, 10, _dot) == [], "An empty graph has no answer: []"


def s33():
    from hnsw import hnsw_bytes
    g = _graph(2, {"a": 0, "b": 1, "c": 2}, [("a", "b", 0), ("a", "c", 0), ("a", "b", 1)])
    got = hnsw_bytes(g, 2)
    assert not math.isclose(got, 8 + 3 * 4 / 3), "Count both ends: a - b is a link in a's set and one in b's"
    _near(got, 8 + 6 * 4 / 3, "2 floats (8 bytes) + 6 stored links of 4 bytes over 3 vectors")


def s34():
    from hnsw import build_hnsw, delete
    vs = _corpus(60, 6, 3, seed=2)
    g = build_hnsw(vs, 4, 1, _dot)
    links = {k: set(v) for k, v in g["links"].items()}
    delete(g, "v7")
    assert "v7" in g["deleted"], "Put the key in graph['deleted']: a tombstone"
    assert {k: set(v) for k, v in g["links"].items()} == links, (
        "Deleting must not touch the links: other nodes reach their neighbours through v7")
    assert "v7" in g["vectors"], "The vector stays: the walk still scores it to pass through"
    _refuses(KeyError, "Deleting a key that is not in the graph", lambda: delete(g, "nope"))


def s35():
    from hnsw import build_hnsw, delete, search_alive
    vs = _corpus(200, 8, 6, seed=6)
    g = build_hnsw(vs, 6, 2, _dot)
    q = world.queries(1, 8, 6, seed=6)[0]
    top = _keys(_exact(q, vs, 8))
    for key in top[:6]:
        delete(g, key)
    got = search_alive(g, q, 5, 20, _dot)
    assert not set(_keys(got)) & set(top[:6]), f"Deleted keys must not come back; got {_keys(got)}"
    assert len(got) == 5, (
        f"6 of the best were deleted; you returned {len(got)} of 5. Filtering the top 5 after the search "
        "leaves too few: widen k and ef by the number of tombstones")
    live = {k: v for k, v in vs.items() if k not in top[:6]}
    assert _keys(search_alive(g, q, 5, 200, _dot)) == _keys(_exact(q, live, 5)), (
        "With a pool as wide as the graph, the answer is the exact top 5 of the live vectors")


# --- quant.py -----------------------------------------------------------------------

def s36():
    from quant import fit_int8
    lo, step = fit_int8({"b": (5.1, 10.0, 1.0), "a": (0.0, 10.0, -1.0), "c": (2.0, 10.0, 0.0)}.values())
    _vec_near(lo, (0.0, 10.0, -1.0), "lo is the smallest value of each dimension")
    _vec_near(step, (5.1 / 255, 1.0, 2 / 255), (
        "step is (largest - smallest) / 255 per dimension, and 1.0 where all values are equal "
        "(a step of 0 would divide by zero)"))


def s37():
    from quant import quantize
    lo, step = (0.0, -1.0), (0.5, 0.01)
    got = quantize((3.3, -0.5), lo, step)
    assert tuple(got) != (6, 50), "Round to the nearest code, do not cut: 3.3 / 0.5 = 6.6 is code 7"
    assert tuple(got) == (7, 50), f"(3.3 - 0) / 0.5 = 6.6 -> 7 and (-0.5 + 1) / 0.01 = 50; got {got!r}"
    assert all(isinstance(c, int) for c in got), f"Codes are ints; got {got!r}"
    got = quantize((130.0, -3.0), lo, step)
    assert tuple(got) != (4, 56), "260 wrapped round to 4: a byte cast wraps. Clamp to 0..255 instead"
    assert tuple(got) == (255, 0), f"Values outside the range clamp to 255 and 0; got {got!r}"


def s38():
    from quant import dequantize
    _vec_near(dequantize((7, 50), (0.0, -1.0), (0.5, 0.01)), (3.5, -0.5), "lo + code * step")
    _vec_near(dequantize((0, 255), (2.0, 2.0), (0.1, 0.1)), (2.0, 27.5), "Code 0 is lo; code 255 is lo + 255 steps")


def s39():
    from quant import dequantize, int8_index, int8_search
    vs = {"a": (0.0, 1.0), "b": (1.0, 0.0), "c": (0.3, 0.7), "d": (0.71, 0.29)}
    index = int8_index(vs)
    q = (3.0, -2.0)
    got = int8_search(index, q, 4, _dot)
    want = {key: _dot(q, dequantize(c, index["lo"], index["step"])) for key, c in index["codes"].items()}
    assert _keys(got)[0] == "b", f"b scores highest; got {_keys(got)}"
    for key, s in got:
        if math.isclose(s, want[key], rel_tol=0, abs_tol=1e-12):
            continue
        restored = dequantize(index["codes"][key], index["lo"], index["step"])
        assert not math.isclose(s, _dot(q, vs[key]), rel_tol=0, abs_tol=1e-12), (
            f"{key}: that is the score of the original vector. Score the RESTORED vector, from the codes")
        assert not math.isclose(s, _dot((1.0, 0.0), restored), rel_tol=0, abs_tol=1e-9), (
            "The query was quantized too: (3, -2) was clamped to (1, 0). Keep the query exact")
        _near(s, want[key], f"The exact query against {key}'s restored vector", tol=1e-12)
    assert _keys(int8_search(index, q, 2, _dot)) == ["b", "d"], "The 2 best, best first"


# --- filters.py ---------------------------------------------------------------------

def s40():
    from filters import matches
    info = {"source": "news", "year": 2021}
    assert matches(info, {"source": "news"}) is True, "source is news: it matches"
    assert matches(info, {"source": "news", "year": 2020}) is False, "Every field must match: year 2021 is not 2020"
    assert matches(info, {"year": {2020, 2021}}) is True, "A set of values allows any of them"
    assert matches(info, {"year": [2019, 2022]}) is False, "2021 is not in [2019, 2022]"
    assert matches(info, {"lang": "en"}) is False, "A field the metadata does not have does not match"
    assert matches(info, {}) is True, "No condition: everything matches"


def _filtered_world():
    vs = {"a": (1.0, 0.0), "b": (0.9, 0.1), "c": (0.8, 0.2), "d": (0.1, 0.9), "e": (0.0, 1.0)}
    meta = {"a": {"s": "x"}, "b": {"s": "x"}, "c": {"s": "x"}, "d": {"s": "p"}, "e": {"s": "p"}}
    return vs, meta


def s41():
    from filters import pre_filter_search
    vs, meta = _filtered_world()
    got = pre_filter_search((1.0, 0.0), vs, meta, {"s": "p"}, 2, _dot)
    assert _keys(got) == ["d", "e"], (
        f"Only d and e are source p: filter first, then the 2 best of those; got {_keys(got)}. "
        "Taking the top 2 first and filtering after leaves nothing")
    got = pre_filter_search((0.0, 1.0), vs, meta, {"s": "x"}, 1, _dot)
    assert _keys(got) == ["c"], f"Among a, b, c the best for (0, 1) is c; got {_keys(got)}"
    far = lambda q, v: -_sq(q, v)
    assert _keys(pre_filter_search((0.2, 0.8), vs, meta, {}, 1, far)) == ["d"], "Use the score you were given"


def s42():
    from filters import post_filter_search
    vs, meta = _filtered_world()
    asked = []

    def search(q, k):
        asked.append(k)
        return _exact(q, vs, k)
    got = post_filter_search(search, meta, {"s": "p"}, (1.0, 0.0), 2)
    assert asked == [2], f"Ask the index for k rows, once; you asked for {asked}"
    assert got == [], (
        f"The top 2 for (1, 0) are a and b, neither is p: the post-filter returns nothing; got {got}. "
        "That is the failure this stage shows")
    got = post_filter_search(search, meta, {"s": "x"}, (0.0, 1.0), 3)
    assert _keys(got) == ["c"], f"Top 3 are e, d, c; only c is x; got {_keys(got)}"


def s43():
    from filters import overfetch_search
    vs, meta = _filtered_world()
    asked = []

    def search(q, k):
        asked.append(k)
        assert len(asked) < 10, "You keep asking: stop when k match or when you asked for all n"
        return _exact(q, vs, k)
    got = overfetch_search(search, meta, {"s": "p"}, (1.0, 0.0), 1, 5)
    assert asked == [1, 2, 4], f"Ask for k, then double: 1, 2, 4 (d is 4th); you asked for {asked}"
    assert _keys(got) == ["d"], f"d is the best p for (1, 0); got {_keys(got)}"
    asked.clear()
    got = overfetch_search(search, meta, {"s": "p"}, (1.0, 0.0), 3, 5)
    assert asked == [3, 6], f"Only 2 are p: ask 3, then 6 (all 5 vectors), then stop; you asked for {asked}"
    assert _keys(got) == ["d", "e"], f"Both p vectors, fewer than k because there are no more; got {_keys(got)}"
    asked.clear()
    got = overfetch_search(search, meta, {"s": "x"}, (1.0, 0.0), 2, 5)
    assert asked == [2] and _keys(got) == ["a", "b"], f"The first ask is enough: return k rows; got {got}, asked {asked}"
    asked.clear()
    got = overfetch_search(search, meta, {"s": "x"}, (0.0, 1.0), 1, 5)
    assert _keys(got) == ["c"], f"The ask for 4 gives e, d, c, b: c and b match, return only k = 1; got {_keys(got)}"


# --- compare.py ---------------------------------------------------------------------

def s44():
    from compare import choose
    rows = [{"name": "flat", "recall": 1.0, "work": 2000, "bytes": 64},
            {"name": "ivf", "recall": 0.93, "work": 300, "bytes": 69},
            {"name": "hnsw", "recall": 0.97, "work": 150, "bytes": 120},
            {"name": "int8", "recall": 0.85, "work": 2000, "bytes": 16}]
    got = choose(rows, 0.9, "work")
    assert got != "int8", "int8 is below the floor of 0.9: only rows that reach it can be chosen"
    assert got == "hnsw", f"Of the rows with recall >= 0.9, hnsw does the least work; got {got!r}"
    assert choose(rows, 0.9, "bytes") == "flat", "By bytes, among flat, ivf and hnsw: flat"
    assert choose(rows, 0.5, "bytes") == "int8", "With a floor of 0.5, int8 is in, and has the fewest bytes"
    assert choose(rows, 0.97, "work") == "hnsw", "0.97 reaches a floor of 0.97"
    tie = [{"name": "b", "recall": 1.0, "work": 5}, {"name": "a", "recall": 1.0, "work": 5}]
    assert choose(tie, 0.9, "work") == "a", "Equal cost: the name that sorts first"
    _refuses(ValueError, "No row here reaches 0.99", lambda: choose(rows[1:], 0.99, "work"))


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 45)]
