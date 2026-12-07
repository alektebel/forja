"""
Lamport clocks — From Scratch
=============================
Source: Lamport 1978; aphyr/distsys-class § Lamport Clocks.

One integer per process. Tick before every local/send event; on receive set
`t = max(local, msg) + 1`. The result is a total order once ties break by
process id — but that order is *not* happens-before for concurrent events.

DESIGN DECISION — increment before assigning the stamp, including on receive?
  Alternatives: stamp then increment; on receive only `t = t_msg + 1`.
  Cost of `t = t_msg + 1`: a busy local process can go backwards relative to
  its own history when a stale message arrives.
  Chosen: always `max(local, t_msg) + 1` on receive; `local + 1` on local/send.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from world import Event, message_edges, scenario_skew


def tick(local: int) -> int:
    """Next Lamport time for a local or send event: local + 1."""
    return local + 1


def on_receive(local: int, msg_time: int) -> int:
    """Next Lamport time for a receive: max(local, msg_time) + 1."""
    return max(local, msg_time) + 1


def stamp_lamport(events: List[Event]) -> List[Event]:
    """Replay events in (tick, eid) order and fill each event's `lamport` field.

    Send stamps are kept in a channel table so the matching recv can read them
    even if the list order is not causal (the scenario is ordered by tick).
    """
    clocks: Dict[str, int] = {}
    wire: Dict[str, int] = {}
    out: List[Event] = []
    for e in sorted(events, key=lambda ev: (ev.tick, ev.eid)):
        local = clocks.get(e.node, 0)
        if e.kind == "recv":
            msg_time = wire.get(e.channel or "", 0)
            t = on_receive(local, msg_time)
            payload = {"lamport": msg_time}
            stamped = Event(**{**e.__dict__, "lamport": t, "msg_payload": payload})
        else:
            t = tick(local)
            stamped = Event(**{**e.__dict__, "lamport": t})
            if e.kind == "send" and e.channel is not None:
                wire[e.channel] = t
        clocks[e.node] = t
        out.append(stamped)
    # Restore original scenario order (by tick, eid already); stable for demos.
    return out


def lamport_order(events: List[Event]) -> List[str]:
    """Sort by (lamport, node, eid). Requires stamp_lamport first."""
    assert all(e.lamport is not None for e in events), "stamp with stamp_lamport first"
    return [e.eid for e in sorted(events, key=lambda e: (e.lamport, e.node, e.eid))]


def respects_message_edges(events: List[Event]) -> List[Tuple[str, str]]:
    """Return (send, recv) pairs where lamport(recv) <= lamport(send) — must be empty."""
    by = {e.eid: e for e in events}
    bad = []
    for s, r in message_edges(events):
        if by[r].lamport is None or by[s].lamport is None:
            bad.append((s, r))
        elif by[r].lamport <= by[s].lamport:
            bad.append((s, r))
    return bad


def _demo() -> None:
    stamped = stamp_lamport(scenario_skew())
    print("lamport:", {e.eid: e.lamport for e in stamped})
    print("order:", " ".join(lamport_order(stamped)))
    print("edge violations:", respects_message_edges(stamped))


if __name__ == "__main__":
    _demo()
