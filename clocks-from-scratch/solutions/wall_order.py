"""
Wall-clock ordering — From Scratch
==================================
Source: aphyr/distsys-class § Wall Clocks.

Wall timestamps look like a total order until NTP jumps, hypervisors pause, or
leap seconds run time backwards. This file makes that failure checkable on the
provided skew scenario: a receive can sort *before* its matching send.

DESIGN DECISION — wall reading = tick + offset, not `time.time()`?
  Alternatives: call the OS clock; inject real NTP.
  Cost of OS clock: the grader becomes flaky and non-reproducible.
  Chosen: integer offsets from `world.SKEW_SCHEDULE` so a backward jump is a
  planted fact, not a race.
"""

from __future__ import annotations

from typing import List, Tuple

from world import Event, message_edges, scenario_skew


def sort_by_wall(events: List[Event]) -> List[str]:
    """Return event ids sorted by wall ascending, breaking ties by eid.

    This is what code does when it logs `datetime.now()` on each node and
    merges the logs. It assumes walls are comparable across nodes.
    """
    return [e.eid for e in sorted(events, key=lambda e: (e.wall, e.eid))]


def causality_violations(events: List[Event]) -> List[Tuple[str, str]]:
    """Pairs (send_eid, recv_eid) where wall order puts recv before send.

    A non-empty list means wall sort is not a causal order on this run.
    """
    order = {eid: i for i, eid in enumerate(sort_by_wall(events))}
    bad = []
    for send_eid, recv_eid in message_edges(events):
        if order[recv_eid] < order[send_eid]:
            bad.append((send_eid, recv_eid))
    return bad


def _demo() -> None:
    events = scenario_skew()
    print("wall order:", " ".join(sort_by_wall(events)))
    print("walls:", {e.eid: e.wall for e in events})
    viol = causality_violations(events)
    print("violations (recv before send by wall):", viol)
    # With b's jump at tick 6, Rc at tick 7 has wall 7-15=-8, while Sb at
    # tick 5 has wall 5+5=10 — so Rc sorts before Sb.


if __name__ == "__main__":
    _demo()
