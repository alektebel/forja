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
    clean = [
        Event(eid=e.eid, node=e.node, tick=e.tick, kind=e.kind, wall=e.wall,
              peer=e.peer, channel=e.channel, msg_from=e.msg_from)
        for e in (events if events is not None else scenario_skew())
    ]
    with_l = {e.eid: e for e in stamp_lamport(clean)}
    with_v = {e.eid: e for e in stamp_vector(clean)}
    out = []
    for e in clean:
        L, V = with_l[e.eid], with_v[e.eid]
        out.append(Event(
            eid=e.eid, node=e.node, tick=e.tick, kind=e.kind, wall=e.wall,
            peer=e.peer, channel=e.channel, msg_from=e.msg_from,
            lamport=L.lamport, vector=V.vector,
            msg_payload=V.msg_payload or L.msg_payload,
        ))
    return out


def vc_concurrent_pairs(events: List[Event]) -> List[Tuple[str, str]]:
    """Pairs with compare == CONCURRENT (eid order lexicographic)."""
    assert all(e.vector is not None for e in events)
    ids = sorted(e.eid for e in events)
    by = {e.eid: e for e in events}
    pairs = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if compare(by[a].vector, by[b].vector) == CONCURRENT:  # type: ignore[arg-type]
                pairs.append((a, b))
    return pairs


def wall_winner(events: List[Event], a: str, b: str) -> str:
    """Which eid wall sort ranks first — the lie you must not ship."""
    order = sort_by_wall(events)
    return a if order.index(a) < order.index(b) else b


def refuse_wall_resolution(events: List[Event]) -> List[Tuple[str, str, str]]:
    """For each VC-concurrent pair, record the invented wall ranking."""
    return [(a, b, wall_winner(events, a, b)) for a, b in vc_concurrent_pairs(events)]


def prove(events: List[Event] | None = None) -> Dict[str, object]:
    """End-to-end report used by the checker and the demo."""
    stamped = stamp_all(events)
    return {
        "wall_violations": causality_violations(stamped),
        "lamport_edge_violations": respects_message_edges(stamped),
        "graph_concurrent": concurrent_pairs(stamped),
        "vc_concurrent": vc_concurrent_pairs(stamped),
        "vc_vs_graph": vc_agrees_with_graph(stamped),
        "refused_wall_winners": refuse_wall_resolution(stamped),
        "stamped": stamped,
    }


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
