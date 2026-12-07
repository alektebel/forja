"""
Progress checker for dylan-from-scratch templates.

    python3 check.py           # stop at first unimplemented step
    python3 check.py 4         # only step 4
    python3 check.py 4 6       # steps 4 through 6
    python3 check.py --all     # everything

Nothing here imports solutions/. It tests YOUR code.
"""

from __future__ import annotations

import pathlib
import shutil
import sys
import traceback
from typing import Callable, List, Tuple

sys.dont_write_bytecode = True
shutil.rmtree(pathlib.Path(__file__).parent / "__pycache__", ignore_errors=True)

PASS, FAIL, TODO, ERROR = "PASS", "FAIL", "TODO", "ERROR"
GREEN, RED, YELLOW, GREY, BOLD, RESET = (
    "\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[1m", "\033[0m")


# ---------------------------------------------------------------------------
# predicates.py
# ---------------------------------------------------------------------------

def check_predicates_atoms() -> None:
    from predicates import matches_cont, matches_over

    f = frozenset({1, 2, 4})
    assert matches_cont(f, frozenset({1, 2})), \
        "cont({1,2}) must match an object that has both labels"
    assert not matches_cont(f, frozenset({1, 2, 5})), \
        "cont requires ⊆ — missing 5 must fail. If this passed you used overlap."
    assert matches_over(f, frozenset({4, 5})), \
        "over({4,5}) must match when any label hits"
    assert not matches_over(f, frozenset({6, 7})), \
        "over with no shared labels must be False"


def check_predicates_complex() -> None:
    from predicates import filter_ids

    cont = filter_ids(("cont", frozenset({1, 2})))
    assert cont == ["o1", "o2", "o5", "o6", "o9"], (
        f"cont{{1,2}} expected o1,o2,o5,o6,o9 got {cont}. "
        "Did you use intersection (overlap) instead of subset?"
    )
    over = filter_ids(("over", frozenset({4, 5})))
    assert "o11" in over and "o6" in over and "o1" not in over, \
        f"over{{4,5}} should include o11,o6 and exclude o1; got {over}"
    both = filter_ids(("and", ("cont", frozenset({1})), ("over", frozenset({4}))))
    assert both == ["o3", "o4", "o5"], f"AND filter mismatch: {both}"


# ---------------------------------------------------------------------------
# exact.py
# ---------------------------------------------------------------------------

def check_exact_topk() -> None:
    from exact import exact_filtered_topk, recall_at_k

    ids, work = exact_filtered_topk((0, 1), ("cont", frozenset({1, 2})), 3)
    assert ids == ["o1", "o2", "o5"], (
        f"exact top-3 cont{{1,2}} near (0,1) must be o1,o2,o5 — got {ids}. "
        "Filter BEFORE ranking; ties break by id."
    )
    assert work == 5, (
        f"work must equal |O_Φ|=5 distance evals, got {work}. "
        "If work==12 you scored everyone then filtered (post-filter as gold)."
    )
    assert recall_at_k(["o1", "o2"], ["o1", "o2", "o5"]) == 2 / 3


# ---------------------------------------------------------------------------
# foils.py
# ---------------------------------------------------------------------------

def check_foils_infilter_trap() -> None:
    from foils import foil_report

    r = foil_report((0, 1), ("cont", frozenset({1, 2})), k=4)
    assert r["pre"]["recall"] == 1.0, "pre-filter scan must hit gold"
    assert r["in"]["recall"] < 1.0, (
        f"in-filter from o1 must miss the far {{o5,o6}} side of FOIL_GRAPH "
        f"(bridge is o11 with label {{4}}); got recall={r['in']['recall']} ids={r['in']['ids']}. "
        "If recall is 1.0 you expanded non-matching neighbors or ignored the graph."
    )
    assert r["post"]["work"] == 12, \
        "post-filter must score all n=12 objects"
    assert r["pre"]["work"] == 5, \
        "pre-filter work should be |O_Φ|=5"


# ---------------------------------------------------------------------------
# label_trie.py
# ---------------------------------------------------------------------------

def check_trie_order_and_region() -> None:
    from label_trie import build_trie, ordered_labels, prefix, region
    from world import labels_of

    t = build_trie()
    assert t.freq[1] >= t.freq[2] >= t.freq[6], \
        "label 1 should be most frequent in the fixture"
    seq = ordered_labels(labels_of("o5"), t.freq)
    assert seq[-1] == "#", "every sequence must end with TERMINAL #"
    assert seq[0] == 1, (
        f"o5 ordered labels should start with 1 (most frequent), got {seq}. "
        "Sort by (-freq, label_id), not raw id or insertion order."
    )
    # o4 = {1,3,4}: freq 4>3 so order is 1,4,3,# — raw id sort would be 1,3,4,#
    seq4 = ordered_labels(labels_of("o4"), t.freq)
    assert seq4 == [1, 4, 3, "#"], (
        f"o4 must be ordered by (-freq, id) → [1,4,3,#], got {seq4}. "
        "If you see [1,3,4,#] you sorted by label id only and ignored frequency."
    )
    # node with label 2 whose prefix is {1,2}
    hit = None
    for n in t.nodes:
        if n.label == 2 and prefix(n) == frozenset({1, 2}):
            hit = n
            break
    assert hit is not None, "expected a trie node for label 2 with prefix {{1,2}}"
    assert region(hit) == {"o1", "o2", "o5", "o6", "o9"}, (
        f"region(u_2) should be the {{1,2}}* objects, got {sorted(region(hit))}"
    )


# ---------------------------------------------------------------------------
# materialize.py
# ---------------------------------------------------------------------------

def check_materialize_log_size() -> None:
    from label_trie import build_trie, region
    from materialize import (
        index_graph_for,
        is_alpha_approximate,
        materialize,
        node_log_size,
        participation_count,
    )

    t = build_trie()
    graphs = materialize(t)
    assert t.root.graph is not None, "root must always materialize a graph"
    assert len(graphs) >= 1
    bad = []
    for u in t.nodes:
        ou = region(u)
        if not ou:
            continue
        g = index_graph_for(u)
        if not is_alpha_approximate(set(g.members), ou, 2.0):
            bad.append(u.node_id)
    assert bad == [], (
        f"Lem 3.4: every region needs a 2-approximate index; violations={bad}. "
        "Materialize when root or log_size(u) < log_size(parent); else share parent."
    )
    # heavy-child: some node should share parent index
    shared = [
        u for u in t.nodes
        if u.parent is not None and u.index_node is u.parent.index_node
        and u.graph is None
    ]
    assert shared, (
        "expected at least one node to share its parent's graph when log_size "
        "does not drop — if every node has its own graph you ignored the share rule"
    )
    assert participation_count(t, "o5") >= 2, (
        "o5 should sit in multiple materialized graphs (logarithmically many)"
    )
    # log_size monotonicity along a path: child's log_size <= parent's
    for u in t.nodes:
        if u.parent is None:
            continue
        assert node_log_size(u) <= node_log_size(u.parent), \
            "region sizes shrink (or tie) down the trie"


# ---------------------------------------------------------------------------
# cover.py
# ---------------------------------------------------------------------------

def check_disjoint_cover() -> None:
    from cover import (
        cover_object_set,
        disjoint_cover,
        regions_disjoint,
        strip_nested,
    )
    from label_trie import build_trie
    from materialize import materialize
    from predicates import filter_ids

    t = build_trie()
    materialize(t)
    # Synthetic nest: root + a child must collapse to root only.
    child = next(c for c in t.root.children.values())
    stripped = strip_nested([t.root, child])
    assert stripped == [t.root], (
        f"strip_nested must drop a node whose ancestor is also in N; got "
        f"{[u.node_id for u in stripped]}. If both remain, regions will overlap."
    )
    for phi in (
        ("cont", frozenset({1, 2})),
        ("over", frozenset({4, 5})),
        ("and", ("cont", frozenset({1})), ("over", frozenset({4}))),
    ):
        n = disjoint_cover(t, phi)
        assert regions_disjoint(n), (
            f"cover regions must be disjoint for {phi}; "
            "strip nested nodes (drop u if an ancestor is also in N)"
        )
        assert cover_object_set(n) == set(filter_ids(phi)), (
            f"cover must equal O_Φ for {phi}: "
            f"got {sorted(cover_object_set(n))} vs {filter_ids(phi)}"
        )


# ---------------------------------------------------------------------------
# search.py
# ---------------------------------------------------------------------------

def check_key_ancestors_and_bridges() -> None:
    from cover import disjoint_cover
    from label_trie import build_trie
    from materialize import materialize
    from search import bridge_fixture, is_key_ancestor, key_ancestors

    t = build_trie()
    materialize(t)
    cover = disjoint_cover(t, ("over", frozenset({4, 5})))
    assert len(cover) >= 2, "over{{4,5}} should span multiple trie regions"
    ka = key_ancestors(cover)
    assert ka, (
        "over{{4,5}} cover should have at least one key ancestor "
        "(a node with cover hits under ≥2 distinct children)"
    )
    for a in ka:
        assert is_key_ancestor(a, cover)
    without, with_br = bridge_fixture()
    assert set(without) <= {"a1", "a2"}, (
        f"without ancestor bridges, walk from a1 must stay in A; got {without}"
    )
    assert "b1" in with_br, (
        f"with key-ancestor bridge a2—b1, B must become reachable; got {with_br}"
    )


def check_dylan_query_recall() -> None:
    from exact import exact_filtered_topk, recall_at_k
    from label_trie import build_trie
    from materialize import materialize
    from search import dylan_query
    from world import QUERIES

    t = build_trie()
    materialize(t)
    for name, (query, phi) in QUERIES.items():
        gold, _ = exact_filtered_topk(query, phi, 3)
        got = dylan_query(t, query, phi, k=3)
        assert recall_at_k(got, gold) == 1.0, (
            f"{name}: dylan_query recall {recall_at_k(got, gold)} "
            f"got {got} gold {gold}. Did graph_set omit cover or key-ancestor graphs?"
        )


# ---------------------------------------------------------------------------
# maintenance.py
# ---------------------------------------------------------------------------

def check_threshold_rebuild() -> None:
    from maintenance import needs_rebuild, simulate_inserts

    assert not needs_rebuild(16, 5, tau=4.0), "16/5=3.2 should not rebuild at tau=4"
    assert not needs_rebuild(16, 4, tau=4.0), "16/4=4.0 is not > tau"
    assert needs_rebuild(16, 3, tau=4.0), (
        "16/3>4 must rebuild. If False you used >= instead of >, or inverted the ratio."
    )
    ledger = simulate_inserts([(16, 5), (16, 6), (16, 3), (16, 3)], tau=4.0)
    assert ledger["eager_rebuilds"] == 4
    assert ledger["threshold_rebuilds"] == 2, (
        f"threshold should rebuild only when ratio > tau; got {ledger}"
    )
    assert ledger["threshold_rebuilds"] < ledger["eager_rebuilds"], \
        "threshold maintenance must be cheaper than eager on this ledger"


# ---------------------------------------------------------------------------
# capstone.py
# ---------------------------------------------------------------------------

def check_capstone() -> None:
    from capstone import prove

    report = prove(k=3)
    assert report["root_2approx"], "root graph must be 2-approx for all objects"
    assert report["o5_participation"] >= 2
    assert report["all_recall_one"], (
        f"every fixture query must hit recall 1.0; got "
        f"{[(r['name'], r['recall'], r['got'], r['gold']) for r in report['queries']]}"
    )
    for r in report["queries"]:
        assert r["cover_disjoint"] and r["cover_equals_phi"], (
            f"{r['name']}: cover must be a disjoint partition of O_Φ"
        )


CHECKS: List[Tuple[str, str, Callable[[], None]]] = [
    ("predicates.py", "containment vs overlap atoms", check_predicates_atoms),
    ("predicates.py", "complex filters on the fixture", check_predicates_complex),
    ("exact.py", "exact filtered top-k + work", check_exact_topk),
    ("foils.py", "in-filter trap on FOIL_GRAPH", check_foils_infilter_trap),
    ("label_trie.py", "frequency order + region(u)", check_trie_order_and_region),
    ("materialize.py", "log_size share rule + 2-approx", check_materialize_log_size),
    ("cover.py", "disjoint cover == O_Φ", check_disjoint_cover),
    ("search.py", "key ancestors + bridge fixture", check_key_ancestors_and_bridges),
    ("search.py", "dylan_query recall on QUERIES", check_dylan_query_recall),
    ("maintenance.py", "threshold vs eager rebuild ledger", check_threshold_rebuild),
    ("capstone.py", "end-to-end prove()", check_capstone),
]


def run_one(check: Callable[[], None]) -> Tuple[str, str]:
    try:
        check()
        return PASS, ""
    except NotImplementedError as exc:
        where = ""
        for frame in reversed(traceback.extract_tb(sys.exc_info()[2])):
            if frame.filename.endswith(".py") and "check.py" not in frame.filename:
                where = f"{frame.filename.split('/')[-1]}:{frame.lineno} in {frame.name}()"
                break
        return TODO, (str(exc) or where)
    except AssertionError as exc:
        return FAIL, str(exc) or "assertion failed"
    except Exception as exc:  # noqa: BLE001
        where = ""
        for frame in reversed(traceback.extract_tb(sys.exc_info()[2])):
            if "check.py" not in frame.filename:
                where = (f"\n      at {frame.filename.split('/')[-1]}:"
                         f"{frame.lineno} in {frame.name}()")
                break
        return ERROR, f"{type(exc).__name__}: {exc}{where}"


def main(argv: List[str]) -> int:
    keep_going = "--all" in argv
    wanted = [int(a) for a in argv if a.isdigit()]
    if len(wanted) > 1:
        wanted = list(range(min(wanted), max(wanted) + 1))

    print(f"\n{BOLD}DYLAN From Scratch — progress check{RESET}")
    print(f"{GREY}implement the templates, re-run this after each step{RESET}\n")

    passed = failed = todo = 0
    first_gap = None

    for index, (filename, title, check) in enumerate(CHECKS, start=1):
        if wanted and index not in wanted:
            continue

        status, detail = run_one(check)
        if status == PASS:
            passed += 1
            print(f"  {GREEN}✓{RESET} {index:>2}. {filename:<20} {title}")
        elif status == TODO:
            todo += 1
            first_gap = first_gap or index
            print(f"  {GREY}·{RESET} {index:>2}. {filename:<20} {title}")
            print(f"      {GREY}not implemented yet"
                  f"{(' — ' + detail) if detail else ''}{RESET}")
            if not keep_going and not wanted:
                remaining = len(CHECKS) - index
                if remaining:
                    print(f"\n  {GREY}({remaining} later checks not run; "
                          f"use --all to run them anyway){RESET}")
                break
        else:
            failed += 1
            first_gap = first_gap or index
            colour = RED if status == FAIL else YELLOW
            print(f"  {colour}✗{RESET} {index:>2}. {filename:<20} {title}")
            for line in detail.splitlines():
                print(f"      {colour}{line}{RESET}")

    total = len(wanted) if wanted else len(CHECKS)
    print(f"\n  {passed}/{total} passing", end="")
    if failed:
        print(f", {RED}{failed} failing{RESET}", end="")
    if todo:
        print(f", {GREY}{todo} to write{RESET}", end="")
    print()

    if passed == len(CHECKS) and not wanted:
        print(f"\n  {GREEN}{BOLD}All checks pass — label filters no longer sparsify the graph into islands.{RESET}")
        print(f"  {GREY}Next stop: vector-index-from-scratch if HNSW layers are still fuzzy,{RESET}")
        print(f"  {GREY}or vector-store-from-scratch for the wire protocol on top.{RESET}\n")
    elif first_gap:
        filename, title, _ = CHECKS[first_gap - 1]
        print(f"\n  {BOLD}Next:{RESET} step {first_gap} — {title} ({filename})")
        print(f"  {GREY}The TODO comments in that file walk through it. "
              f"Stuck? solutions/{filename}{RESET}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
