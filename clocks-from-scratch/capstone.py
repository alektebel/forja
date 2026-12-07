"""
Capstone — stamp, detect concurrency, refuse a wall winner
==========================================================
Source: aphyr/distsys-class § Vector Clocks ("the past is shared; the present
is independent"); stop-here boundary before `dynamo-paper` sibling merge.

Wire Lamport + vector stamps onto the skew scenario, list concurrent pairs
from VCs, and prove wall order must not elect a winner among them.

DESIGN DECISION — detect concurrency from VCs, not from the graph, in the
capstone API?
  Alternatives: only graph; only Lamport inequality.
  Cost of Lamport: never reports concurrent.
  Chosen: VC compare == CONCURRENT is what a replica would see on the wire;
  the graph check stays in happen_before as the proof they agree.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from happen_before import concurrent_pairs, vc_agrees_with_graph
from lamport import respects_message_edges, stamp_lamport
from vector_clock import CONCURRENT, compare, stamp_vector
from wall_order import causality_violations, sort_by_wall
from world import Event, scenario_skew


def stamp_all(events: List[Event] | None = None) -> List[Event]:
    """Stamp a clean copy with both Lamport and vector clocks."""
    # TODO: stamp_lamport + stamp_vector on a clean copy; merge fields per eid
    raise NotImplementedError("stamp_all")


def vc_concurrent_pairs(events: List[Event]) -> List[Tuple[str, str]]:
    """Pairs with compare == CONCURRENT (eid order lexicographic)."""
    # TODO: Pairs whose vector compare is CONCURRENT
    raise NotImplementedError("vc_concurrent_pairs")


def wall_winner(events: List[Event], a: str, b: str) -> str:
    """Which eid wall sort ranks first — the lie you must not ship."""
    # TODO: Earlier eid in sort_by_wall
    raise NotImplementedError("wall_winner")


def refuse_wall_resolution(events: List[Event]) -> List[Tuple[str, str, str]]:
    """For each VC-concurrent pair, record the invented wall ranking."""
    # TODO: Map each VC-concurrent pair to (a,b,wall_winner)
    raise NotImplementedError("refuse_wall_resolution")


def prove(events: List[Event] | None = None) -> Dict[str, object]:
    """End-to-end report used by the checker and the demo."""
    # TODO: Assemble the end-to-end report dict
    raise NotImplementedError("prove")


def _demo() -> None:
    report = prove()
    print("wall violations:", report["wall_violations"])
    print("lamport edge violations:", report["lamport_edge_violations"])
    print("graph concurrent:", report["graph_concurrent"])
    print("vc concurrent:", report["vc_concurrent"])
    print("vc vs graph:", report["vc_vs_graph"])
    print("refused wall winners:", report["refused_wall_winners"])
    for e in report["stamped"]:  # type: ignore[union-attr]
        print(f"  {e.eid}: L={e.lamport} V={e.vector} wall={e.wall}")


if __name__ == "__main__":
    _demo()
