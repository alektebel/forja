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
    # TODO: filter_ids then exact rank; work = |admissible|
    raise NotImplementedError("prefilter_scan")


def postfilter_expand(
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    overfetch: int,
) -> Tuple[List[str], int]:
    """Graph-free global top-(k*overfetch), then keep those matching Φ.

    Work = n (scores everyone). Selective Φ often returns < k matches.
    """
    # TODO: score ALL objects; keep top k*overfetch; then filter by phi
    raise NotImplementedError("postfilter_expand")


def infilter_walk(
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    entry: str,
    ef: int = 8,
) -> Tuple[List[str], int]:
    """Best-first on FOIL_GRAPH, expanding only neighbors that match Φ."""
    # TODO: foil_graph_index().search with admit = matches(labels, phi); entry fixed
    raise NotImplementedError("infilter_walk")


def foil_report(query: Tuple[int, int], phi: Pred, k: int = 3) -> Dict[str, object]:
    """Compare the three foils to exact gold on one query."""
    # TODO: exact gold vs pre/post/in; include recall_at_k for each
    raise NotImplementedError("foil_report")


def _demo() -> None:
    phi = ("cont", frozenset({1, 2}))
    r = foil_report((0, 1), phi, k=4)
    print("gold:", r["gold"])
    print("pre recall/work:", r["pre"]["recall"], r["pre"]["work"])
    print("post recall/work:", r["post"]["recall"], r["post"]["work"])
    print("in  recall/work:", r["in"]["recall"], r["in"]["work"], "ids", r["in"]["ids"])


if __name__ == "__main__":
    _demo()
