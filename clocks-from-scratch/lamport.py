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
    # TODO: local + 1
    raise NotImplementedError("tick")


def on_receive(local: int, msg_time: int) -> int:
    """Next Lamport time for a receive: max(local, msg_time) + 1."""
    # TODO: max(local, msg_time) + 1 — never msg_time + 1 alone
    raise NotImplementedError("on_receive")


def stamp_lamport(events: List[Event]) -> List[Event]:
    """Replay events in (tick, eid) order and fill each event's `lamport` field.

    Send stamps are kept in a channel table so the matching recv can read them
    even if the list order is not causal (the scenario is ordered by tick).
    """
    # TODO: Replay by (tick,eid); keep channel→lamport wire table; fill Event.lamport
    raise NotImplementedError("stamp_lamport")


def lamport_order(events: List[Event]) -> List[str]:
    """Sort by (lamport, node, eid). Requires stamp_lamport first."""
    # TODO: Sort by (lamport, node, eid)
    raise NotImplementedError("lamport_order")


def respects_message_edges(events: List[Event]) -> List[Tuple[str, str]]:
    """Return (send, recv) pairs where lamport(recv) <= lamport(send) — must be empty."""
    # TODO: Pairs where lamport(recv) <= lamport(send)
    raise NotImplementedError("respects_message_edges")


def _demo() -> None:
    stamped = stamp_lamport(scenario_skew())
    print("lamport:", {e.eid: e.lamport for e in stamped})
    print("order:", " ".join(lamport_order(stamped)))
    print("edge violations:", respects_message_edges(stamped))


if __name__ == "__main__":
    _demo()
