"""
Lamport total order — From Scratch
==================================
Source: aphyr/distsys-class § Lamport Clocks (total-order caveat).

Given Lamport stamps, break ties with process id to get a total order that
*extends* the partial causal order: if a happens-before b then
order(a) < order(b). The converse is false — concurrent events still get ranked.

DESIGN DECISION — tie-break by node name string, not by eid?
  Alternatives: arbitrary eid; wall clock; random.
  Cost of eid: hides that the total order invents an inter-process ranking.
  Chosen: node name, matching Lamport's "process ids are totally ordered".
"""

from __future__ import annotations

from typing import List, Tuple

from happen_before import concurrent_pairs, hb
from lamport import lamport_order, stamp_lamport
from world import Event, scenario_skew


def total_order(events: List[Event]) -> List[str]:
    """Lamport number, then node id, then eid. Requires stamped lamport fields."""
    return lamport_order(events)


def extends_happens_before(events: List[Event]) -> List[Tuple[str, str]]:
    """Pairs where a hb b but total_order ranks b before a — must be empty."""
    order = {eid: i for i, eid in enumerate(total_order(events))}
    ids = [e.eid for e in events]
    bad = []
    for a in ids:
        for b in ids:
            if a != b and hb(events, a, b) and order[a] >= order[b]:
                bad.append((a, b))
    return bad


def concurrent_but_ordered(events: List[Event]) -> List[Tuple[str, str]]:
    """Concurrent pairs that the total order nevertheless ranks — the caveat."""
    order = {eid: i for i, eid in enumerate(total_order(events))}
    ranked = []
    for a, b in concurrent_pairs(events):
        if order[a] != order[b]:
            first, second = (a, b) if order[a] < order[b] else (b, a)
            ranked.append((first, second))
    return ranked


def _demo() -> None:
    stamped = stamp_lamport(scenario_skew())
    # also need vectors? concurrent_pairs uses graph only — ok on any events
    print("total order:", " ".join(total_order(stamped)))
    print("HB extensions broken:", extends_happens_before(stamped))
    print("concurrent yet ranked:", concurrent_but_ordered(stamped))


if __name__ == "__main__":
    _demo()
