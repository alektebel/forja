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
    # TODO: same_node_edges + message_edges
    raise NotImplementedError("causal_edges")


def happens_before_closure(events: List[Event]) -> Dict[str, Set[str]]:
    """Map eid -> set of eids that strictly happen-before it (transitive)."""
    # TODO: Transitive closure of causal_edges into pred[eid]
    raise NotImplementedError("happens_before_closure")


def hb(events: List[Event], a: str, b: str) -> bool:
    """True iff a happens-before b (strict) in the event graph."""
    # TODO: a in happens_before_closure(events)[b]
    raise NotImplementedError("hb")


def concurrent_pairs(events: List[Event]) -> List[Tuple[str, str]]:
    """Unordered pairs {a,b} with a < b lexicographically that are concurrent."""
    # TODO: Unordered pairs with no HB either way
    raise NotImplementedError("concurrent_pairs")


def vc_agrees_with_graph(events: List[Event]) -> List[Tuple[str, str, str]]:
    """Return disagreements: (a, b, reason) where VC compare ≠ graph HB.

    Requires events already stamped with vectors.
    """
    # TODO: Compare VC relation to graph HB; return disagreement triples
    raise NotImplementedError("vc_agrees_with_graph")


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
