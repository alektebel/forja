"""
Progress checker for clocks-from-scratch templates.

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
# wall_order.py
# ---------------------------------------------------------------------------

def check_wall_sort() -> None:
    from wall_order import sort_by_wall
    from world import scenario_skew

    events = scenario_skew()
    order = sort_by_wall(events)
    assert order == sorted(order, key=lambda eid: (
        next(e.wall for e in events if e.eid == eid), eid)), \
        "sort_by_wall must sort by (wall, eid) ascending"
    assert set(order) == {e.eid for e in events}, \
        "sort_by_wall dropped or invented event ids"


def check_wall_violations() -> None:
    from wall_order import causality_violations
    from world import scenario_skew

    viol = causality_violations(scenario_skew())
    assert ("Sb", "Rc") in viol, (
        "expected (Sb, Rc) in causality_violations — b's wall jumps backward "
        "at tick 6 so Rc's wall is less than Sb's. If this is empty you sorted "
        "by tick instead of wall, or ignored message_edges.")
    assert all(isinstance(p, tuple) and len(p) == 2 for p in viol), \
        "causality_violations must return a list of (send, recv) tuples"


# ---------------------------------------------------------------------------
# lamport.py
# ---------------------------------------------------------------------------

def check_lamport_rules() -> None:
    from lamport import on_receive, tick

    assert tick(0) == 1 and tick(4) == 5, \
        "tick must be local + 1"
    assert on_receive(5, 3) == 6, (
        "on_receive(5, 3) must be 6 = max(5,3)+1. If you got 4 you used "
        "msg+1 and ignored the local clock — a busy node would go backwards.")
    assert on_receive(2, 9) == 10, \
        "on_receive must take max(local, msg) before adding one"


def check_lamport_stamp() -> None:
    from lamport import respects_message_edges, stamp_lamport
    from world import scenario_skew

    stamped = stamp_lamport(scenario_skew())
    by = {e.eid: e for e in stamped}
    assert by["La"].lamport == 1 and by["Sa"].lamport == 2, \
        "a should tick 1 then 2 on La, Sa"
    assert by["Rb"].lamport == 3, (
        f"Rb should be max(0, Sa=2)+1 = 3, got {by['Rb'].lamport}. "
        "Did the recv read the send's stamp from the channel table?")
    assert by["Rc"].lamport == 6, \
        f"Rc should be 6 (after Sb=5), got {by['Rc'].lamport}"
    assert respects_message_edges(stamped) == [], (
        f"Lamport stamps must rise across send→recv; violations="
        f"{respects_message_edges(stamped)}")


# ---------------------------------------------------------------------------
# vector_clock.py
# ---------------------------------------------------------------------------

def check_vc_primitives() -> None:
    from vector_clock import (
        AFTER, BEFORE, CONCURRENT, EQUAL, compare, counter, descends_from,
        increment, merge,
    )

    assert counter({}, "a") == 0, "missing keys are 0, not an error"
    c1 = increment({}, "a")
    assert c1 == {"a": 1} and counter({}, "a") == 0, \
        "increment must return a NEW dict; do not mutate the input"
    c2 = increment(c1, "a")
    assert c2 == {"a": 2}
    m = merge({"a": 2, "b": 1}, {"a": 1, "c": 4})
    assert m == {"a": 2, "b": 1, "c": 4}, f"pointwise max failed: {m}"
    assert descends_from({"a": 2, "b": 1}, {"a": 2})
    assert not descends_from({"a": 2}, {"a": 2, "b": 1})
    assert compare({"a": 1}, {"a": 1}) == EQUAL
    assert compare({"a": 1}, {"a": 2}) == BEFORE, (
        "compare(a,b)==BEFORE means a happened before b (b dominates a)")
    assert compare({"a": 2}, {"a": 1}) == AFTER
    assert compare({"a": 1}, {"b": 1}) == CONCURRENT, (
        "independent increments are concurrent — if you compared sums or "
        "lexicographic tuples you invented an order")


def check_vc_stamp() -> None:
    from vector_clock import CONCURRENT, BEFORE, compare, stamp_vector
    from world import scenario_skew

    stamped = stamp_vector(scenario_skew())
    by = {e.eid: e.vector for e in stamped}
    assert by["La"] == {"a": 1}
    assert by["Sa"] == {"a": 2}
    assert by["Rb"] == {"a": 2, "b": 1}, (
        f"Rb should merge Sa's {{a:2}} then inc b → {{a:2,b:1}}, got {by['Rb']}. "
        "On receive: merge(local, msg) THEN increment self — order matters.")
    assert by["Lc"] == {"c": 1}
    assert compare(by["Lb"], by["Lc"]) == CONCURRENT
    assert compare(by["Sa"], by["Rb"]) == BEFORE
    assert compare(by["Lb"], by["Rc"]) == BEFORE


# ---------------------------------------------------------------------------
# happen_before.py
# ---------------------------------------------------------------------------

def check_hb_graph() -> None:
    from happen_before import concurrent_pairs, hb
    from world import scenario_skew

    events = scenario_skew()
    assert hb(events, "La", "Rb"), "La happens-before Rb via Sa"
    assert hb(events, "Sa", "Rc"), "message chain Sa→Rb→…→Rc"
    assert not hb(events, "Lb", "Lc"), "Lb and Lc share no path — concurrent"
    assert not hb(events, "Lc", "Lb")
    pairs = concurrent_pairs(events)
    assert ("Lb", "Lc") in pairs, f"expected (Lb,Lc) concurrent, got {pairs}"
    assert ("La", "Lc") in pairs


def check_hb_matches_vc() -> None:
    from happen_before import vc_agrees_with_graph
    from vector_clock import stamp_vector
    from world import scenario_skew

    stamped = stamp_vector(scenario_skew())
    bad = vc_agrees_with_graph(stamped)
    assert bad == [], (
        f"VC compare must match the happens-before graph; disagreements={bad}. "
        "Usual cause: compare() flipped BEFORE/AFTER, or missing keys not 0.")


# ---------------------------------------------------------------------------
# total_order.py
# ---------------------------------------------------------------------------

def check_total_extends_hb() -> None:
    from lamport import stamp_lamport
    from total_order import concurrent_but_ordered, extends_happens_before, total_order
    from world import scenario_skew

    stamped = stamp_lamport(scenario_skew())
    assert extends_happens_before(stamped) == [], (
        f"total order must extend happens-before; broken={extends_happens_before(stamped)}. "
        "Sort by (lamport, node, eid) — not by wall, not by eid alone.")
    ranked = concurrent_but_ordered(stamped)
    assert ranked, (
        "concurrent_but_ordered must be non-empty — that is the Lamport caveat: "
        "a total order ranks events that are causally incomparable.")
    assert any(set(p) == {"Lb", "Lc"} or set(p) == {"La", "Lc"} for p in ranked), \
        f"expected Lb/Lc or La/Lc among ranked concurrent pairs, got {ranked}"
    order = total_order(stamped)
    assert len(order) == len(set(order)) == len(stamped), \
        "total_order must be a permutation of all event ids"


# ---------------------------------------------------------------------------
# capstone.py
# ---------------------------------------------------------------------------

def check_capstone() -> None:
    from capstone import prove

    report = prove()
    assert ("Sb", "Rc") in report["wall_violations"], \
        "capstone must still see the wall causality violation"
    assert report["lamport_edge_violations"] == [], \
        "Lamport must respect send→recv after stamp_all"
    assert report["vc_vs_graph"] == [], \
        f"VC must agree with graph: {report['vc_vs_graph']}"
    assert set(report["vc_concurrent"]) == set(report["graph_concurrent"]), (
        "vc_concurrent and graph_concurrent must be the same set of pairs"
    )
    refused = report["refused_wall_winners"]
    assert refused, "refuse_wall_resolution must list concurrent pairs"
    for a, b, winner in refused:
        assert winner in (a, b), "wall winner must be one of the pair"
    stamped = report["stamped"]
    assert all(e.lamport is not None and e.vector is not None for e in stamped), \
        "stamp_all must fill both lamport and vector"


CHECKS: List[Tuple[str, str, Callable[[], None]]] = [
    ("wall_order.py", "sort events by wall", check_wall_sort),
    ("wall_order.py", "wall order violates send→recv under skew", check_wall_violations),
    ("lamport.py", "tick / on_receive rules", check_lamport_rules),
    ("lamport.py", "stamp scenario; edges rise", check_lamport_stamp),
    ("vector_clock.py", "increment / merge / compare", check_vc_primitives),
    ("vector_clock.py", "stamp scenario; Lb ∥ Lc", check_vc_stamp),
    ("happen_before.py", "graph happens-before + concurrent pairs", check_hb_graph),
    ("happen_before.py", "VC agrees with the graph", check_hb_matches_vc),
    ("total_order.py", "extends HB; ranks concurrent events", check_total_extends_hb),
    ("capstone.py", "stamp_all + refuse wall winners", check_capstone),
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

    print(f"\n{BOLD}Clocks From Scratch — progress check{RESET}")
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
        print(f"\n  {GREEN}{BOLD}All checks pass — wall time lied, clocks told the truth.{RESET}")
        print(f"  {GREY}Next stop: dynamo-paper for sibling reconciliation,{RESET}")
        print(f"  {GREY}or consistency-models-from-scratch for the memory models.{RESET}\n")
    elif first_gap:
        filename, title, _ = CHECKS[first_gap - 1]
        print(f"\n  {BOLD}Next:{RESET} step {first_gap} — {title} ({filename})")
        print(f"  {GREY}The TODO comments in that file walk through it. "
              f"Stuck? solutions/{filename}{RESET}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
