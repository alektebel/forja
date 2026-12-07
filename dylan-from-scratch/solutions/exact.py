"""
Exact label-filtered top-k — From Scratch
=========================================
Source: arXiv:2611.12539 Def 2.1–2.2.

Gold standard for every later approximation: filter by Φ, then rank by
squared L2 to q (ties broken by object id). Count distance evaluations as work.

DESIGN DECISION — filter then rank, never rank then filter?
  Alternatives: retrieve global top-(k+slack) then drop non-matches (post-filter).
  Cost of post-filter as gold: selective Φ can drop everyone in the slack window,
  so the "exact" answer is wrong.
  Chosen: admissible set first, then top-k among them.
"""

from __future__ import annotations

from typing import List, Tuple

from predicates import Pred, filter_ids, matches
from world import OBJECTS, distance, labels_of


def exact_filtered_topk(
    query: Tuple[int, int],
    phi: Pred,
    k: int,
) -> Tuple[List[str], int]:
    """Return (top-k ids, work) where work = #distance evaluations."""
    admissible = filter_ids(phi)
    scored = []
    work = 0
    for oid in admissible:
        scored.append((distance(oid, query), oid))
        work += 1
    scored.sort(key=lambda t: (t[0], t[1]))
    return [oid for _, oid in scored[:k]], work


def recall_at_k(approx: List[str], gold: List[str]) -> float:
    """|approx ∩ gold| / |gold|, or 1.0 if gold is empty."""
    if not gold:
        return 1.0
    return len(set(approx) & set(gold)) / len(gold)


def _demo() -> None:
    q, phi = (0, 1), ("cont", frozenset({1, 2}))
    ids, work = exact_filtered_topk(q, phi, 3)
    print("exact top-3 cont{1,2}:", ids, "work=", work)


if __name__ == "__main__":
    _demo()
