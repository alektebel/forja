"""
Provided world for dylan-from-scratch — NOT an exercise.

Tiny corpus shaped like the DYLAN paper's running example (label sets +
vectors), plus a planted sparse FOIL_GRAPH where selective in-filtering
disconnects qualified objects. GraphIndex is a stdlib best-first walk over an
explicit adjacency; DYLAN materialization builds complete graphs on a region
so the graded lesson is *which* regions get a graph (α-approx), not HNSW layers.

Source: arXiv:2611.12539 §2 / Fig. 1–3 (toy scale).
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple

# --- corpus -----------------------------------------------------------------

# object_id -> (vector, label frozenset). Labels are positive ints.
# Frequency (for trie order): 1 appears most, then 2, 4, 3, 5, 6.
OBJECTS: Dict[str, Tuple[Tuple[int, int], frozenset]] = {
    "o1": ((0, 0), frozenset({1, 2})),
    "o2": ((1, 0), frozenset({1, 2})),
    "o3": ((8, 0), frozenset({1, 4})),
    "o4": ((9, 1), frozenset({1, 3, 4})),
    "o5": ((2, 3), frozenset({1, 2, 4})),
    "o6": ((3, 3), frozenset({1, 2, 5})),
    "o7": ((20, 0), frozenset({6})),
    "o8": ((21, 1), frozenset({6, 3})),
    "o9": ((4, 8), frozenset({1, 2, 3})),
    "o10": ((5, 8), frozenset({1, 5})),
    "o11": ((12, 5), frozenset({4})),
    "o12": ((13, 5), frozenset({4, 5})),
}

TERMINAL = "#"  # paper's end-of-label-set marker


def labels_of(oid: str) -> frozenset:
    return OBJECTS[oid][1]


def vector_of(oid: str) -> Tuple[int, int]:
    return OBJECTS[oid][0]


def all_ids() -> List[str]:
    return sorted(OBJECTS)


def squared_l2(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def distance(oid: str, query: Tuple[int, int]) -> int:
    return squared_l2(vector_of(oid), query)


# --- foil graph (selective in-filter trap) ----------------------------------
# Qualified under cont({1,2}): o1,o2,o5,o6,o9.
# Path between the {o1,o2} cluster and {o5,o6} goes through o11 (label {4} only).
# In-filter walk from o1 cannot reach o5/o6 without expanding a non-matching node.

FOIL_GRAPH: Dict[str, Set[str]] = {
    "o1": {"o2", "o11"},
    "o2": {"o1", "o11"},
    "o5": {"o6", "o11"},
    "o6": {"o5", "o11"},
    "o9": {"o10"},
    "o10": {"o9", "o11"},
    "o11": {"o1", "o2", "o5", "o6", "o10", "o3"},
    "o3": {"o11", "o4"},
    "o4": {"o3"},
    "o7": {"o8"},
    "o8": {"o7"},
    "o12": {"o11"},
}


# --- tiny graph index -------------------------------------------------------

@dataclass
class GraphIndex:
    """Member set + undirected adjacency + best-first filtered search."""

    members: Set[str] = field(default_factory=set)
    neighbors: Dict[str, Set[str]] = field(default_factory=dict)
    name: str = ""

    def add_vertex(self, oid: str) -> None:
        self.members.add(oid)
        self.neighbors.setdefault(oid, set())

    def add_edge(self, a: str, b: str) -> None:
        if a == b:
            return
        self.add_vertex(a)
        self.add_vertex(b)
        self.neighbors[a].add(b)
        self.neighbors[b].add(a)

    def make_complete(self) -> None:
        ids = sorted(self.members)
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                self.add_edge(a, b)

    def search(
        self,
        query: Tuple[int, int],
        k: int,
        ef: int,
        admit: Callable[[str], bool],
        entry_points: Optional[Iterable[str]] = None,
        max_expand: int = 64,
    ) -> List[str]:
        """Best-first walk; only admitted vertices enter the result pool.

        Work is counted as distance evaluations (vector accesses).
        """
        entries = [e for e in (entry_points or self.members) if e in self.members]
        if not entries:
            entries = sorted(self.members)
        visited: Set[str] = set()
        # candidate min-heap by distance
        cand: List[Tuple[int, str]] = []
        results: List[Tuple[int, str]] = []  # max-heap via negative dist
        work = 0

        def consider(oid: str) -> None:
            nonlocal work
            if oid in visited or oid not in self.members:
                return
            visited.add(oid)
            if not admit(oid):
                return
            d = distance(oid, query)
            work += 1
            heapq.heappush(cand, (d, oid))
            heapq.heappush(results, (-d, oid))
            if len(results) > max(ef, k):
                heapq.heappop(results)

        for e in entries:
            consider(e)

        expanded = 0
        while cand and expanded < max_expand:
            d, v = heapq.heappop(cand)
            if len(results) >= ef and d > -results[0][0]:
                break
            expanded += 1
            for w in sorted(self.neighbors.get(v, ())):
                consider(w)

        ordered = sorted(((-neg, oid) for neg, oid in results), key=lambda t: (t[0], t[1]))
        self.last_work = work  # type: ignore[attr-defined]
        return [oid for _, oid in ordered[:k]]


def build_complete_graph(member_ids: Iterable[str], name: str = "") -> GraphIndex:
    g = GraphIndex(name=name)
    for oid in member_ids:
        g.add_vertex(oid)
    g.make_complete()
    return g


def foil_graph_index() -> GraphIndex:
    g = GraphIndex(name="foil")
    for u, vs in FOIL_GRAPH.items():
        g.add_vertex(u)
        for v in vs:
            g.add_edge(u, v)
    return g


QUERIES = {
    # near the {1,2} cluster
    "q_cont_12": ((0, 1), ("cont", frozenset({1, 2}))),
    # overlap 4 or 5 — spans several trie regions
    "q_over_45": ((3, 3), ("over", frozenset({4, 5}))),
    # complex: cont({1}) AND over({4})
    "q_and": ((2, 2), ("and", ("cont", frozenset({1})), ("over", frozenset({4})))),
}


def _demo() -> None:
    print("n objects:", len(OBJECTS))
    print("o5 labels:", sorted(labels_of("o5")))
    g = foil_graph_index()
    print("foil degree o11:", len(g.neighbors["o11"]))


if __name__ == "__main__":
    _demo()
