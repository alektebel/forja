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
    # TODO: Delegate to lamport_order
    raise NotImplementedError("total_order")


def extends_happens_before(events: List[Event]) -> List[Tuple[str, str]]:
    """Pairs where a hb b but total_order ranks b before a — must be empty."""
    # TODO: Pairs where a hb b but total_order ranks b first
    raise NotImplementedError("extends_happens_before")


def concurrent_but_ordered(events: List[Event]) -> List[Tuple[str, str]]:
    """Concurrent pairs that the total order nevertheless ranks — the caveat."""
    # TODO: Concurrent pairs that total_order still ranks
    raise NotImplementedError("concurrent_but_ordered")


def _demo() -> None:
    stamped = stamp_lamport(scenario_skew())
    # also need vectors? concurrent_pairs uses graph only — ok on any events
    print("total order:", " ".join(total_order(stamped)))
    print("HB extensions broken:", extends_happens_before(stamped))
    print("concurrent yet ranked:", concurrent_but_ordered(stamped))


if __name__ == "__main__":
    _demo()
