"""
Selective graph materialization — From Scratch
==============================================
Source: arXiv:2611.12539 Def 3.3, Lem 3.4–3.5, Alg 1 buildGraph.

log_size(u) = floor(log2 |O_u|). Materialize a graph on O_u when u is the root
or log_size(u) < log_size(parent); otherwise share the parent's index and mark
u as the parent's heavy child. Each materialized graph is complete on its
members (HNSW layers are vector-index-from-scratch — not this course).

DESIGN DECISION — share while log_size stays equal, rematerialize when it drops?
  Alternatives: one graph per trie node; one global graph only.
  Cost of every node: near-quadratic space. Cost of only leaves: fragmented
  navigability (UNG-shaped). Chosen: paper's log_size rule → 2-approximate
  index for every region (Lem 3.4).
"""

from __future__ import annotations

import math
from typing import Dict, List, Set

from label_trie import LabelTrie, TrieNode, ancestors, build_trie, region
from world import GraphIndex, build_complete_graph


def log_size(n_objects: int) -> int:
    """floor(log2 n); define log_size(0)=log_size(1)=-inf handled as -1 for empty/singleton edge."""
    if n_objects <= 0:
        return -1
    return int(math.floor(math.log2(n_objects)))


def node_log_size(node: TrieNode) -> int:
    return log_size(len(region(node)))


def is_alpha_approximate(graph_members: Set[str], target: Set[str], alpha: float) -> bool:
    """Def 3.3: target ⊆ members and |members|/|target| ≤ alpha (empty target → members empty)."""
    if not target:
        return len(graph_members) == 0
    if not target <= graph_members:
        return False
    return len(graph_members) / len(target) <= alpha + 1e-12


def materialize(trie: LabelTrie) -> Dict[str, GraphIndex]:
    """Walk the trie; attach graph / index_node / heavy_child. Return name→graph."""
    graphs: Dict[str, GraphIndex] = {}

    def build_graph(u: TrieNode) -> None:
        ou = region(u)
        parent = u.parent
        if parent is None or node_log_size(u) < node_log_size(parent):
            g = build_complete_graph(ou, name=u.node_id)
            u.graph = g
            u.index_node = u
            graphs[u.node_id] = g
        else:
            u.index_node = parent.index_node
            u.graph = None
            parent.heavy_child = u
        for child in u.children.values():
            build_graph(child)

    build_graph(trie.root)
    return graphs


def index_graph_for(node: TrieNode) -> GraphIndex:
    """The graph used to search region(node): node.index_node.graph."""
    assert node.index_node is not None and node.index_node.graph is not None, (
        "call materialize() first"
    )
    return node.index_node.graph


def participation_count(trie: LabelTrie, oid: str) -> int:
    """How many *materialized* graphs contain oid as a vertex."""
    n = 0
    for u in trie.nodes:
        if u.graph is not None and oid in u.graph.members:
            n += 1
    return n


def _demo() -> None:
    t = build_trie()
    graphs = materialize(t)
    print("materialized graphs:", len(graphs))
    root_g = t.root.graph
    assert root_g is not None
    print("root |OG|:", len(root_g.members))
    # every node should have a 2-approx index
    bad = []
    for u in t.nodes:
        ou = region(u)
        if not ou:
            continue
        g = index_graph_for(u)
        if not is_alpha_approximate(g.members, ou, 2.0):
            bad.append(u.node_id)
    print("2-approx violations:", bad)
    print("o5 participation:", participation_count(t, "o5"))


if __name__ == "__main__":
    _demo()
