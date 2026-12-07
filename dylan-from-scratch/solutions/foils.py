"""
Pre-filter / post-filter / in-filter foils — From Scratch
========================================================
Source: arXiv:2611.12539 §1 (why label-filtered ANNS is hard).

Three naive ways to combine a flat graph with Φ — each fails a different way
on the planted FOIL_GRAPH under selective containment.

DESIGN DECISION — grade the *failure modes*, not a production HNSW?
  Alternatives: import vector-index HNSW and hope a random graph sparsifies.
  Cost: flaky checks; the paper's point is structural, not statistical.
  Chosen: fixed FOIL_GRAPH where cont({1,2}) nodes are only bridged via o11
  (label {4}), so in-filter from the {o1,o2} side cannot reach {o5,o6}.
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from exact import exact_filtered_topk, recall_at_k
from predicates import Pred, filter_ids, matches
from world import (
    OBJECTS,
    distance,
    foil_graph_index,
    labels_of,
)


def prefilter_scan(query: Tuple[int, int], phi: Pred, k: int) -> Tuple[List[str], int]:
    """Label index first, then exact scan of matches (no graph). Work = |O_Φ|."""
    admissible = filter_ids(phi)
    scored = [(distance(oid, query), oid) for oid in admissible]
    scored.sort(key=lambda t: (t[0], t[1]))
    return [oid for _, oid in scored[:k]], len(admissible)


def postfilter_expand(
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    overfetch: int,
) -> Tuple[List[str], int]:
    """Graph-free global top-(k*overfetch), then keep those matching Φ.

    Work = n (scores everyone). Selective Φ often returns < k matches.
    """
    scored = [(distance(oid, query), oid) for oid in OBJECTS]
    scored.sort(key=lambda t: (t[0], t[1]))
    pool = [oid for _, oid in scored[: max(k * overfetch, k)]]
    kept = [oid for oid in pool if matches(labels_of(oid), phi)]
    return kept[:k], len(OBJECTS)


def infilter_walk(
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    entry: str,
    ef: int = 8,
) -> Tuple[List[str], int]:
    """Best-first on FOIL_GRAPH, expanding only neighbors that match Φ."""
    g = foil_graph_index()

    def admit(oid: str) -> bool:
        return matches(labels_of(oid), phi)

    ids = g.search(query, k=k, ef=ef, admit=admit, entry_points=[entry])
    return ids, getattr(g, "last_work", 0)


def foil_report(query: Tuple[int, int], phi: Pred, k: int = 3) -> Dict[str, object]:
    """Compare the three foils to exact gold on one query."""
    gold, gold_work = exact_filtered_topk(query, phi, k)
    pre_ids, pre_work = prefilter_scan(query, phi, k)
    # overfetch=1: selective Φ often drops members of the global top-k window
    post_ids, post_work = postfilter_expand(query, phi, k, overfetch=1)
    # Start from o1 — on the far side of the o11 bridge for cont{1,2}.
    in_ids, in_work = infilter_walk(query, phi, k, entry="o1")
    return {
        "gold": gold,
        "pre": {"ids": pre_ids, "work": pre_work, "recall": recall_at_k(pre_ids, gold)},
        "post": {"ids": post_ids, "work": post_work, "recall": recall_at_k(post_ids, gold)},
        "in": {"ids": in_ids, "work": in_work, "recall": recall_at_k(in_ids, gold)},
        "gold_work": gold_work,
    }


def _demo() -> None:
    phi = ("cont", frozenset({1, 2}))
    r = foil_report((0, 1), phi, k=4)
    print("gold:", r["gold"])
    print("pre recall/work:", r["pre"]["recall"], r["pre"]["work"])
    print("post recall/work:", r["post"]["recall"], r["post"]["work"])
    print("in  recall/work:", r["in"]["recall"], r["in"]["work"], "ids", r["in"]["ids"])


if __name__ == "__main__":
    _demo()
