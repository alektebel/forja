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
    # TODO: build_trie(); materialize(trie); return trie
    raise NotImplementedError("build_index")


def run_query(trie, name: str, k: int = 3) -> Dict[str, object]:
    # TODO: exact gold vs dylan_query; cover stats + key_ancestors
    raise NotImplementedError("run_query")


def prove(k: int = 3) -> Dict[str, object]:
    """Full report used by the checker and the __main__ demo."""
    # TODO: build_index; run all QUERIES; root 2-approx; all_recall_one
    raise NotImplementedError("prove")


def _demo() -> None:
    report = prove()
    print("graphs:", report["n_graphs"], "o5 in", report["o5_participation"])
    print("root 2-approx:", report["root_2approx"])
    for r in report["queries"]:
        print(r["name"], "recall", r["recall"], "got", r["got"], "gold", r["gold"])
    print("all_recall_one:", report["all_recall_one"])


if __name__ == "__main__":
    _demo()
