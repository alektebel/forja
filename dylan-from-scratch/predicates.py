"""
Label predicates for filtered ANNS — From Scratch
=================================================
Source: arXiv:2611.12539 Def 2.2 (label-filtered NNS predicates).

An object with label set f_o matches:
  cont(f_q)  iff  f_q ⊆ f_o          (containment)
  over(f_q)  iff  f_q ∩ f_o ≠ ∅     (overlap)
Complex filters are ∧ / ∨ of those atoms.

DESIGN DECISION — encode Φ as nested tuples, not a string DSL?
  Alternatives: parse "cont(1,2) AND over(4)"; class hierarchy.
  Cost of strings: checker ambiguity and off-by-one parse bugs.
  Chosen: ('cont', frozenset), ('over', frozenset),
          ('and', left, right), ('or', left, right).
"""

from __future__ import annotations

from typing import Any, FrozenSet, Iterable, List, Set, Tuple

from world import OBJECTS, labels_of

Pred = Any  # nested tuple form above


def matches_cont(f_o: FrozenSet[int], f_q: FrozenSet[int]) -> bool:
    """Containment: every query label appears on the object."""
    # TODO: f_q <= f_o  (subset)
    raise NotImplementedError("matches_cont")


def matches_over(f_o: FrozenSet[int], f_q: FrozenSet[int]) -> bool:
    """Overlap: at least one query label appears on the object."""
    # TODO: not f_q.isdisjoint(f_o)
    raise NotImplementedError("matches_over")


def matches(f_o: FrozenSet[int], phi: Pred) -> bool:
    """Evaluate Φ against one object's label set."""
    # TODO: Dispatch on phi[0]: cont/over/and/or
    raise NotImplementedError("matches")


def filter_ids(phi: Pred, ids: Iterable[str] | None = None) -> List[str]:
    """Return object ids (sorted) that satisfy Φ."""
    # TODO: sorted ids where matches(labels_of(oid), phi)
    raise NotImplementedError("filter_ids")


def _demo() -> None:
    cont = ("cont", frozenset({1, 2}))
    over = ("over", frozenset({4, 5}))
    print("cont{1,2}:", filter_ids(cont))
    print("over{4,5}:", filter_ids(over))
    print("and:", filter_ids(("and", ("cont", frozenset({1})), ("over", frozenset({4})))))


if __name__ == "__main__":
    _demo()
