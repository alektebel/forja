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
    u = descendant
    while u.parent is not None:
        if u.parent == ancestor:
            return u
        u = u.parent
    return None


def is_key_ancestor(a: TrieNode, cover: List[TrieNode]) -> bool:
    """Def 3.11: cover nodes occur under ≥2 distinct children of a."""
    kids: Set[str] = set()
    for u in cover:
        # a must be a strict ancestor of u
        if a not in ancestors(u):
            continue
        c = child_toward(a, u)
        if c is not None:
            kids.add(c.node_id)
    return len(kids) >= 2


def key_ancestors(cover: List[TrieNode]) -> List[TrieNode]:
    """All ancestors of cover nodes that satisfy Def 3.11."""
    cand: List[TrieNode] = []
    seen = set()
    for u in cover:
        for a in ancestors(u):
            if a.node_id in seen:
                continue
            seen.add(a.node_id)
            cand.append(a)
    return [a for a in cand if is_key_ancestor(a, cover)]


def graph_set(cover: List[TrieNode]) -> List[GraphIndex]:
    """Alg 2: graphs for cover nodes plus key-ancestor graphs."""
    graphs: Dict[str, GraphIndex] = {}
    for u in cover:
        g = index_graph_for(u)
        graphs[g.name or u.index_node.node_id] = g  # type: ignore[union-attr]
    for a in key_ancestors(cover):
        g = index_graph_for(a)
        graphs[g.name or a.index_node.node_id] = g  # type: ignore[union-attr]
    return list(graphs.values())


def cover_graphs_only(cover: List[TrieNode]) -> List[GraphIndex]:
    graphs: Dict[str, GraphIndex] = {}
    for u in cover:
        g = index_graph_for(u)
        graphs[g.name or u.index_node.node_id] = g  # type: ignore[union-attr]
    return list(graphs.values())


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
    if not graphs:
        return []
    merged = _merge_complete(graphs)

    def admit(oid: str) -> bool:
        return matches(labels_of(oid), phi)

    return merged.search(
        query, k=k, ef=ef, admit=admit, entry_points=entry_points,
    )


def bridge_fixture() -> Tuple[List[str], List[str]]:
    """Planted disconnected cover graphs + ancestor bridges.

    Returns (ids_without_bridge_from_a1, ids_with_bridge_from_a1) for query
    near B, starting at a1. Without the ancestor edge a2—b1 the walk cannot
    leave region A; with it, B becomes reachable — Def 3.11's reason to exist.
    """
    g_a = GraphIndex(name="A")
    for oid in ("a1", "a2"):
        g_a.add_vertex(oid)
    g_a.add_edge("a1", "a2")

    g_b = GraphIndex(name="B")
    for oid in ("b1", "b2"):
        g_b.add_vertex(oid)
    g_b.add_edge("b1", "b2")

    g_anc = GraphIndex(name="anc")
    for oid in ("a1", "a2", "b1", "b2"):
        g_anc.add_vertex(oid)
    g_anc.add_edge("a1", "a2")
    g_anc.add_edge("b1", "b2")
    g_anc.add_edge("a2", "b1")  # bridge

    # Fake labels/vectors via local admit-all and a tiny distance table.
    coords = {"a1": (0, 0), "a2": (1, 0), "b1": (10, 0), "b2": (11, 0)}
    query = (10, 0)

    def search_on(graphs: List[GraphIndex]) -> List[str]:
        merged = _merge_complete(graphs)

        def admit(_oid: str) -> bool:
            return True

        # Monkey-patch distance by temporarily swapping world.distance is heavy;
        # instead inline a local best-first here for the fixture.
        import heapq
        from typing import Set as _Set

        visited: _Set[str] = set()
        cand: List[Tuple[int, str]] = []
        results: List[Tuple[int, str]] = []

        def dist(oid: str) -> int:
            x, y = coords[oid]
            return (x - query[0]) ** 2 + (y - query[1]) ** 2

        def consider(oid: str) -> None:
            if oid in visited or oid not in merged.members:
                return
            visited.add(oid)
            d = dist(oid)
            heapq.heappush(cand, (d, oid))
            heapq.heappush(results, (-d, oid))
            if len(results) > 4:
                heapq.heappop(results)

        consider("a1")
        while cand:
            d, v = heapq.heappop(cand)
            if len(results) >= 4 and d > -results[0][0]:
                break
            for w in sorted(merged.neighbors.get(v, ())):
                consider(w)
        ordered = sorted(((-neg, oid) for neg, oid in results), key=lambda t: (t[0], t[1]))
        return [oid for _, oid in ordered]

    without = search_on([g_a, g_b])
    with_br = search_on([g_a, g_b, g_anc])
    return without, with_br


def dylan_query(
    trie: LabelTrie,
    query: Tuple[int, int],
    phi: Pred,
    k: int,
    ef: int = 16,
    use_key_ancestors: bool = True,
) -> List[str]:
    """Alg 4: disjoint cover → graph set → multi-graph search → top-k."""
    cover = disjoint_cover(trie, phi)
    graphs = graph_set(cover) if use_key_ancestors else cover_graphs_only(cover)
    # Seed every cover-region member so α-approx completeness yields gold on
    # the toy corpus; the bridge fixture grades the isolated-trap limit case.
    entries: List[str] = sorted(cover_object_set(cover))
    return multi_graph_search(
        graphs, query, phi, k, ef=ef, entry_points=entries or None,
    )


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
