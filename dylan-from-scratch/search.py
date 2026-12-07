"""
Key ancestors + cross-region multi-graph search — From Scratch
==============================================================
Source: arXiv:2611.12539 Def 3.11, Alg 2–4.

Cover graphs alone may be disconnected across trie regions. A trie node a is a
*key ancestor* of N when nodes of N appear under two or more distinct children
of a — its graph can bridge those subtrees. DYLAN-Query gathers G = cover
graphs ∪ key-ancestor graphs, then runs a filtered multi-graph walk.

DESIGN DECISION — always add key-ancestor graphs, not only cover graphs?
  Alternatives: search each cover graph and merge top-k; one shared priority
  queue without ancestor bridges.
  Cost of isolation: search trapped in one region (paper Example 3.13–3.14).
  Chosen: Def 3.11 key ancestors restore cross-region edges.
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from cover import cover_object_set, disjoint_cover
from label_trie import LabelTrie, TrieNode, ancestors, build_trie, region
from materialize import index_graph_for, materialize
from predicates import Pred, matches
from world import GraphIndex, labels_of


def child_toward(ancestor: TrieNode, descendant: TrieNode) -> TrieNode | None:
    """Which child of `ancestor` lies on the path to `descendant`?"""
    # TODO: walk parent pointers until parent is ancestor; return that child
    raise NotImplementedError("child_toward")


def is_key_ancestor(a: TrieNode, cover: List[TrieNode]) -> bool:
    """Def 3.11: cover nodes occur under ≥2 distinct children of a."""
    # TODO: cover nodes under ≥2 distinct children of a
    raise NotImplementedError("is_key_ancestor")


def key_ancestors(cover: List[TrieNode]) -> List[TrieNode]:
    """All ancestors of cover nodes that satisfy Def 3.11."""
    # TODO: ancestors of cover nodes that pass is_key_ancestor
    raise NotImplementedError("key_ancestors")


def graph_set(cover: List[TrieNode]) -> List[GraphIndex]:
    """Alg 2: graphs for cover nodes plus key-ancestor graphs."""
    # TODO: index graphs for cover ∪ key_ancestors
    raise NotImplementedError("graph_set")


def cover_graphs_only(cover: List[TrieNode]) -> List[GraphIndex]:
    # TODO: index graphs for cover only
    raise NotImplementedError("cover_graphs_only")


def _merge_complete(graphs: List[GraphIndex]) -> GraphIndex:
    """Union members; keep edges that exist in any graph (bridges matter)."""
    merged = GraphIndex(name="multi")
    for g in graphs:
        for oid in g.members:
            merged.add_vertex(oid)
        for u, vs in g.neighbors.items():
            for v in vs:
                merged.add_edge(u, v)
    return merged


def multi_graph_search(
    graphs: List[GraphIndex],
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    ef: int = 16,
    entry_points: List[str] | None = None,
) -> List[str]:
    """Filtered walk over the union of selected graphs (Alg 3, simplified)."""
    # TODO: merge graphs; search with admit=matches(phi)
    raise NotImplementedError("multi_graph_search")


def bridge_fixture() -> Tuple[List[str], List[str]]:
    """Planted disconnected cover graphs + ancestor bridges.

    Returns (ids_without_bridge_from_a1, ids_with_bridge_from_a1) for query
    near B, starting at a1. Without the ancestor edge a2—b1 the walk cannot
    leave region A; with it, B becomes reachable — Def 3.11's reason to exist.
    """
    # TODO: A and B disconnected; ancestor adds a2—b1; compare walks from a1
    raise NotImplementedError("bridge_fixture")


def dylan_query(
    trie: LabelTrie,
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    ef: int = 16,
    use_key_ancestors: bool = True,
) -> List[str]:
    """Alg 4: disjoint cover → graph set → multi-graph search → top-k."""
    # TODO: disjoint_cover → graph_set → multi_graph_search
    raise NotImplementedError("dylan_query")


def _demo() -> None:
    t = build_trie()
    materialize(t)
    phi = ("over", frozenset({4, 5}))
    cover = disjoint_cover(t, phi)
    print("cover:", [u.node_id for u in cover], "objs", sorted(cover_object_set(cover)))
    ka = key_ancestors(cover)
    print("key ancestors:", [a.node_id for a in ka])
    q = (3, 3)
    print("dylan:", dylan_query(t, q, phi, k=5))
    w0, w1 = bridge_fixture()
    print("bridge without:", w0, "with:", w1)


if __name__ == "__main__":
    _demo()
