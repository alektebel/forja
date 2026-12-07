"""
Provided world for clocks-from-scratch — NOT an exercise.

Integer-tick fabric: nodes with wall-clock offsets (including backward jumps),
local / send / recv events, and fixed scenarios. No sockets, no threads, no
`time.time()`. Learners stamp and order; they do not invent the network.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Tuple

Kind = Literal["local", "send", "recv"]


@dataclass(frozen=True)
class Event:
    """One recorded step on one node.

    `wall` is that node's wall reading at the tick (base tick + offset).
    `lamport` / `vector` are filled by the learner's stampers (start as None).
    `msg_from` / `msg_payload` are set on recv events.
    """

    eid: str
    node: str
    tick: int
    kind: Kind
    wall: int
    peer: Optional[str] = None          # send: destination; recv: source
    channel: Optional[str] = None       # pairs a send with its recv
    msg_from: Optional[str] = None
    msg_payload: Optional[dict] = None  # stamps carried on the wire
    lamport: Optional[int] = None
    vector: Optional[Dict[str, int]] = None


@dataclass
class NodeState:
    node: str
    wall_offset: int = 0
    lamport: int = 0
    vector: Dict[str, int] = field(default_factory=dict)


# Wall offset schedules: tick -> absolute offset for that node.
# A negative step is a backward jump (Cloudflare / NTP leap anecdote shape).
SKEW_SCHEDULE: Dict[str, List[Tuple[int, int]]] = {
    # node a is the reference
    "a": [(0, 0)],
    # b runs 5 ahead, then jumps backward by 20 at tick 6 (wall goes down)
    "b": [(0, 5), (6, -15)],
    # c is chronically 3 behind
    "c": [(0, -3)],
}


def wall_at(node: str, tick: int) -> int:
    """Wall reading = tick + latest offset whose start_tick <= tick."""
    schedule = SKEW_SCHEDULE[node]
    offset = schedule[0][1]
    for start, off in schedule:
        if start <= tick:
            offset = off
        else:
            break
    return tick + offset


def _base_events() -> List[Event]:
    """Causal chain a --m1--> b --m2--> c, plus two concurrent locals on b and c.

    Timeline (logical intent):
      tick 1: a local La
      tick 2: a send m1 to b
      tick 3: b recv m1
      tick 4: b local Lb
      tick 5: b send m2 to c
      tick 5: c local Lc          concurrent with Lb (no message between them)
      tick 7: c recv m2           after b's backward wall jump at tick 6
    """
    raw = [
        ("La", "a", 1, "local", None, None),
        ("Sa", "a", 2, "send", "b", "m1"),
        ("Rb", "b", 3, "recv", "a", "m1"),
        ("Lb", "b", 4, "local", None, None),
        ("Sb", "b", 5, "send", "c", "m2"),
        ("Lc", "c", 5, "local", None, None),
        ("Rc", "c", 7, "recv", "b", "m2"),
    ]
    out: List[Event] = []
    for eid, node, tick, kind, peer, channel in raw:
        out.append(Event(
            eid=eid, node=node, tick=tick, kind=kind,  # type: ignore[arg-type]
            wall=wall_at(node, tick),
            peer=peer, channel=channel,
            msg_from=peer if kind == "recv" else None,
        ))
    return out


def scenario_skew() -> List[Event]:
    """Fresh copy of the skewed scenario (no stamps yet)."""
    return list(_base_events())


def send_payloads(events: List[Event]) -> Dict[str, dict]:
    """Map channel -> payload dict from send events that already carry stamps."""
    out: Dict[str, dict] = {}
    for e in events:
        if e.kind == "send" and e.channel is not None:
            payload = {}
            if e.lamport is not None:
                payload["lamport"] = e.lamport
            if e.vector is not None:
                payload["vector"] = dict(e.vector)
            out[e.channel] = payload
    return out


def attach_recv_payloads(events: List[Event]) -> List[Event]:
    """Copy send stamps onto matching recv events (by channel)."""
    payloads = send_payloads(events)
    out: List[Event] = []
    for e in events:
        if e.kind == "recv" and e.channel in payloads:
            out.append(Event(**{**e.__dict__, "msg_payload": dict(payloads[e.channel])}))
        else:
            out.append(e)
    return out


def by_id(events: List[Event]) -> Dict[str, Event]:
    return {e.eid: e for e in events}


def message_edges(events: List[Event]) -> List[Tuple[str, str]]:
    """(send_eid, recv_eid) pairs sharing a channel."""
    sends = {e.channel: e.eid for e in events if e.kind == "send"}
    edges = []
    for e in events:
        if e.kind == "recv" and e.channel in sends:
            edges.append((sends[e.channel], e.eid))
    return edges


def same_node_edges(events: List[Event]) -> List[Tuple[str, str]]:
    """Program order: consecutive events on the same node, by tick then eid."""
    by_node: Dict[str, List[Event]] = {}
    for e in events:
        by_node.setdefault(e.node, []).append(e)
    edges = []
    for node_events in by_node.values():
        ordered = sorted(node_events, key=lambda e: (e.tick, e.eid))
        for a, b in zip(ordered, ordered[1:]):
            edges.append((a.eid, b.eid))
    return edges
