"""
Threshold-based index maintenance — From Scratch
=================================================
Source: arXiv:2611.12539 §3.3 (dynamic updates), Thm 3.15 idea.

Insertions change |O_u| along a root-to-leaf path. Rebuilding every shared
graph on every insert is correct but expensive. DYLAN rebuilds when the
materialized graph has drifted too far from its target region — we grade the
predicate |O_G| / |O_u| > τ (paper relaxes the 2-approx bound to 4 after updates).

DESIGN DECISION — threshold rebuild vs eager rebuild on every insert?
  Alternatives: rebuild all graphs on the path every time; never rebuild
  (let α grow without bound).
  Cost of eager: amortized insert tracks full HNSW rebuilds. Cost of never:
  search scans far too many foreign vertices.
  Chosen: rebuild iff |members|/|region| > tau (default 4).
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from label_trie import LabelTrie, TrieNode, build_trie, ordered_labels, region
from materialize import is_alpha_approximate, log_size, materialize, node_log_size
from world import OBJECTS, GraphIndex, TERMINAL, build_complete_graph, labels_of


def needs_rebuild(graph_size: int, region_size: int, tau: float = 4.0) -> bool:
    """True when the shared graph is too large relative to its target region."""
    if region_size <= 0:
        return graph_size > 0
    return graph_size / region_size > tau


def eager_rebuild_cost(path_materialized: int) -> int:
    """Eager strategy: pay one rebuild per materialized node on the insert path."""
    return path_materialized


def threshold_rebuild_cost(
    graph_size: int,
    region_size_before: int,
    region_size_after: int,
    tau: float = 4.0,
) -> int:
    """Pay 1 if the post-insert ratio exceeds tau, else 0."""
    # After insert, region grew; graph may still be the old shared set.
    new_region = region_size_after
    # approximate: graph unchanged until rebuild
    return 1 if needs_rebuild(graph_size, new_region, tau=tau) else 0


def simulate_inserts(
    sizes: List[Tuple[int, int]],
    tau: float = 4.0,
) -> Dict[str, int]:
    """Ledger over a sequence of (graph_size, region_size_after_insert) snapshots.

    `sizes` is provided-world style: each tuple is the state *after* one insert
    for a single shared graph under test.
    """
    eager = 0
    thresh = 0
    for graph_size, region_after in sizes:
        eager += 1  # eager rebuilds every insert
        if needs_rebuild(graph_size, region_after, tau=tau):
            thresh += 1
    return {"eager_rebuilds": eager, "threshold_rebuilds": thresh, "tau": tau}


def rematerialize_node(node: TrieNode) -> GraphIndex:
    """Rebuild a complete graph on the current region(node)."""
    g = build_complete_graph(region(node), name=node.node_id)
    node.graph = g
    node.index_node = node
    return g


def _demo() -> None:
    # Shared graph stuck at 16 members while region grows 5 → 8 (still under 4x)
    # then region stays 8 while graph concept drifts — use explicit ledger.
    ledger = simulate_inserts([
        (16, 5),   # 16/5 = 3.2 → no
        (16, 6),   # 2.66 → no
        (16, 4),   # 4.0 → no (need > tau)
        (16, 3),   # 5.33 → yes
        (16, 3),   # yes again if not rebuilt in this sim
    ], tau=4.0)
    print(ledger)
    assert ledger["threshold_rebuilds"] < ledger["eager_rebuilds"]


if __name__ == "__main__":
    _demo()
