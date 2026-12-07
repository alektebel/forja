"""
Vector clocks — From Scratch
============================
Source: aphyr/distsys-class § Vector Clocks.

A map node -> counter. Increment own entry on every event; on receive take
pointwise max with the message then increment self. Compare:

  A before B  iff  all A[i] <= B[i] and at least one strict <
  concurrent  iff  neither before the other (and not equal)

Missing keys read as 0. That is the whole API.

DESIGN DECISION — plain dict of ints, no truncation timestamps?
  Alternatives: Dynamo-style (node -> (counter, ts)) with MAX_ENTRIES.
  Cost of truncation: false concurrency; that lesson lives in `dynamo-paper`.
  Chosen: unbounded counters so compare is exact — this course is about the
  partial order, not GC.
"""

from __future__ import annotations

from typing import Dict, List, Mapping, Optional, Tuple

from world import Event, scenario_skew

BEFORE = "BEFORE"
AFTER = "AFTER"
EQUAL = "EQUAL"
CONCURRENT = "CONCURRENT"


def counter(clock: Mapping[str, int], node: str) -> int:
    """This node's entry, or 0 if absent."""
    # TODO: clock.get(node, 0)
    raise NotImplementedError("counter")


def increment(clock: Mapping[str, int], node: str) -> Dict[str, int]:
    """Return a NEW clock with `node` bumped by one."""
    # TODO: Copy dict, bump node by 1, return the copy
    raise NotImplementedError("increment")


def merge(a: Mapping[str, int], b: Mapping[str, int]) -> Dict[str, int]:
    """Pointwise maximum over the union of keys."""
    # TODO: Pointwise max over union of keys
    raise NotImplementedError("merge")


def descends_from(a: Mapping[str, int], b: Mapping[str, int]) -> bool:
    """True if a saw everything b saw: all b[i] <= a[i]."""
    # TODO: All keys: counter(a,k) >= counter(b,k)
    raise NotImplementedError("descends_from")


def compare(a: Mapping[str, int], b: Mapping[str, int]) -> str:
    """EQUAL / BEFORE / AFTER / CONCURRENT."""
    # TODO: EQUAL / AFTER / BEFORE / CONCURRENT from descends_from both ways
    raise NotImplementedError("compare")


def stamp_vector(events: List[Event]) -> List[Event]:
    """Replay events in (tick, eid) order; fill `vector` on each event."""
    # TODO: On recv: merge(local, msg) then increment self; wire carries send vector
    raise NotImplementedError("stamp_vector")


def _demo() -> None:
    stamped = stamp_vector(scenario_skew())
    print("vectors:")
    for e in stamped:
        print(f"  {e.eid}: {e.vector}")
    by = {e.eid: e.vector for e in stamped}
    print("Lb vs Lc:", compare(by["Lb"], by["Lc"]))
    print("Sa vs Rb:", compare(by["Sa"], by["Rb"]))


if __name__ == "__main__":
    _demo()
