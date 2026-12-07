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
    return int(clock.get(node, 0))


def increment(clock: Mapping[str, int], node: str) -> Dict[str, int]:
    """Return a NEW clock with `node` bumped by one."""
    out = {k: int(v) for k, v in clock.items()}
    out[node] = counter(out, node) + 1
    return out


def merge(a: Mapping[str, int], b: Mapping[str, int]) -> Dict[str, int]:
    """Pointwise maximum over the union of keys."""
    keys = set(a) | set(b)
    return {k: max(counter(a, k), counter(b, k)) for k in keys}


def descends_from(a: Mapping[str, int], b: Mapping[str, int]) -> bool:
    """True if a saw everything b saw: all b[i] <= a[i]."""
    keys = set(a) | set(b)
    return all(counter(a, k) >= counter(b, k) for k in keys)


def compare(a: Mapping[str, int], b: Mapping[str, int]) -> str:
    """EQUAL / BEFORE / AFTER / CONCURRENT."""
    a_from_b = descends_from(a, b)
    b_from_a = descends_from(b, a)
    if a_from_b and b_from_a:
        return EQUAL
    if a_from_b:
        return AFTER  # a dominates b → a happened after b
    if b_from_a:
        return BEFORE
    return CONCURRENT


def stamp_vector(events: List[Event]) -> List[Event]:
    """Replay events in (tick, eid) order; fill `vector` on each event."""
    clocks: Dict[str, Dict[str, int]] = {}
    wire: Dict[str, Dict[str, int]] = {}
    out: List[Event] = []
    for e in sorted(events, key=lambda ev: (ev.tick, ev.eid)):
        local = dict(clocks.get(e.node, {}))
        if e.kind == "recv":
            msg = wire.get(e.channel or "", {})
            merged = merge(local, msg)
            stamped_clock = increment(merged, e.node)
            payload = {"vector": dict(msg)}
            stamped = Event(
                **{**e.__dict__, "vector": stamped_clock, "msg_payload": payload}
            )
        else:
            stamped_clock = increment(local, e.node)
            stamped = Event(**{**e.__dict__, "vector": stamped_clock})
            if e.kind == "send" and e.channel is not None:
                wire[e.channel] = dict(stamped_clock)
        clocks[e.node] = dict(stamped_clock)
        out.append(stamped)
    return out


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
