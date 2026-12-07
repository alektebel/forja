"""
DYLAN end-to-end — From Scratch
===============================
Source: arXiv:2611.12539 Alg 1 + Alg 4.

Build the frequency-ordered trie, selectively materialize graphs, answer the
fixture queries, and compare recall to exact filtered top-k.

DESIGN DECISION — capstone composes prior modules, no new index math?
  Alternatives: a second full reimplementation in one file.
  Cost of reimplementation: drifts from the graded contracts.
  Chosen: import trie → materialize → dylan_query; report recall and cover size.
"""

from __future__ import annotations

from typing import Dict, List

from cover import cover_object_set, disjoint_cover, regions_disjoint
from exact import exact_filtered_topk, recall_at_k
from label_trie import build_trie
from materialize import is_alpha_approximate, materialize, participation_count
from predicates import filter_ids
from search import dylan_query, key_ancestors
from world import QUERIES


def build_index():
    """Trie + selective graphs. Returns the LabelTrie."""
    trie = build_trie()
    materialize(trie)
    return trie


def run_query(trie, name: str, k: int = 3) -> Dict[str, object]:
    query, phi = QUERIES[name]
    gold, _ = exact_filtered_topk(query, phi, k)
    got = dylan_query(trie, query, phi, k=k)
    cover = disjoint_cover(trie, phi)
    return {
        "name": name,
        "gold": gold,
        "got": got,
        "recall": recall_at_k(got, gold),
        "cover_nodes": [u.node_id for u in cover],
        "cover_disjoint": regions_disjoint(cover),
        "cover_equals_phi": cover_object_set(cover) == set(filter_ids(phi)),
        "key_ancestors": [a.node_id for a in key_ancestors(cover)],
    }


def prove(k: int = 3) -> Dict[str, object]:
    """Full report used by the checker and the __main__ demo."""
    trie = build_index()
    reports = [run_query(trie, name, k=k) for name in sorted(QUERIES)]
    from label_trie import region

    root = trie.root
    ok_alpha = is_alpha_approximate(root.graph.members, region(root), 2.0)
    return {
        "n_graphs": sum(1 for u in trie.nodes if u.graph is not None),
        "o5_participation": participation_count(trie, "o5"),
        "root_2approx": ok_alpha,
        "queries": reports,
        "all_recall_one": all(r["recall"] == 1.0 for r in reports),
    }


def _demo() -> None:
    report = prove()
    print("graphs:", report["n_graphs"], "o5 in", report["o5_participation"])
    print("root 2-approx:", report["root_2approx"])
    for r in report["queries"]:
        print(r["name"], "recall", r["recall"], "got", r["got"], "gold", r["gold"])
    print("all_recall_one:", report["all_recall_one"])


if __name__ == "__main__":
    _demo()
