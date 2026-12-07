"""
Happens-before — From Scratch
=============================
Source: Lamport 1978; aphyr/distsys-class causality diagrams.

Two definitions that must agree on the provided scenarios:

1. Graph: transitive closure of (program order on a node ∪ send→recv edges).
2. Clocks: vector A happens-before B iff compare(A,B) == BEFORE… wait —
   if A is BEFORE B in compare()? Our compare says BEFORE when a is dominated
   by b, i.e. a happened before b when compare(a,b) == BEFORE... 

   compare(a,b) == BEFORE  means descends_from(b,a) and not vice versa
   → b saw everything a saw → a happened before b. Yes.

DESIGN DECISION — compute HB from the graph as ground truth, VCs as the test?
  Alternatives: trust VCs alone; trust Lamport numbers.
  Cost of Lamport: concurrent events get an arbitrary order.
  Chosen: Floyd-Warshall (or repeated DFS) over the tiny event graph is the
  judge; VC stamps must match it.
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from world import Event, message_edges, same_node_edges
from vector_clock import BEFORE, CONCURRENT, EQUAL, AFTER, compare


def causal_edges(events: List[Event]) -> List[Tuple[str, str]]:
    """Immediate happens-before edges: program order + message delivery."""
    return same_node_edges(events) + message_edges(events)


def happens_before_closure(events: List[Event]) -> Dict[str, Set[str]]:
    """Map eid -> set of eids that strictly happen-before it (transitive)."""
    ids = [e.eid for e in events]
    pred: Dict[str, Set[str]] = {i: set() for i in ids}
    for a, b in causal_edges(events):
        pred[b].add(a)
    # Transitive closure: repeatedly absorb predecessors' predecessors.
    changed = True
    while changed:
        changed = False
        for i in ids:
            extra: Set[str] = set()
            for p in pred[i]:
                extra |= pred[p]
            extra -= pred[i]
            extra.discard(i)
            if extra:
                pred[i] |= extra
                changed = True
    return pred


def hb(events: List[Event], a: str, b: str) -> bool:
    """True iff a happens-before b (strict) in the event graph."""
    return a in happens_before_closure(events)[b]


def concurrent_pairs(events: List[Event]) -> List[Tuple[str, str]]:
    """Unordered pairs {a,b} with a < b lexicographically that are concurrent."""
    ids = sorted(e.eid for e in events)
    closure = happens_before_closure(events)
    pairs = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if a not in closure[b] and b not in closure[a]:
                pairs.append((a, b))
    return pairs


def vc_agrees_with_graph(events: List[Event]) -> List[Tuple[str, str, str]]:
    """Return disagreements: (a, b, reason) where VC compare ≠ graph HB.

    Requires events already stamped with vectors.
    """
    by = {e.eid: e for e in events}
    assert all(e.vector is not None for e in events), "stamp_vector first"
    bad = []
    ids = [e.eid for e in events]
    closure = happens_before_closure(events)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            rel = compare(by[a].vector, by[b].vector)  # type: ignore[arg-type]
            a_hb_b = a in closure[b]
            b_hb_a = b in closure[a]
            if a_hb_b and rel != BEFORE:
                bad.append((a, b, f"graph says {a}<->{b} but VC={rel}"))
            elif b_hb_a and rel != AFTER:
                bad.append((a, b, f"graph says {b}<->{a} but VC={rel}"))
            elif (not a_hb_b) and (not b_hb_a) and rel not in (CONCURRENT, EQUAL):
                # EQUAL only if same stamp (shouldn't happen for distinct events)
                if rel != CONCURRENT:
                    bad.append((a, b, f"graph concurrent but VC={rel}"))
    return bad


def _demo() -> None:
    from vector_clock import stamp_vector
    from world import scenario_skew

    stamped = stamp_vector(scenario_skew())
    print("concurrent:", concurrent_pairs(stamped))
    print("VC disagreements:", vc_agrees_with_graph(stamped))
    print("La hb Rb?", hb(stamped, "La", "Rb"))
    print("Lb hb Lc?", hb(stamped, "Lb", "Lc"))


if __name__ == "__main__":
    _demo()
