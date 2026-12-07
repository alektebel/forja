"""
Disjoint cover set for a label filter — From Scratch
====================================================
Source: arXiv:2611.12539 Def 3.10, Alg 2 (contSearch / overSearch / complexSearch).

Given Φ, find trie nodes N whose regions partition O_Φ. Containment walks I_{lmax};
overlap walks each I_l with a prefix-disjointness guard; complex AND/OR combines
recursively. Nested duplicates are stripped so regions do not overlap.

DESIGN DECISION — strip nested covers after the Alg-2 collection?
  Alternatives: trust the raw N; recompute covers from leaves upward.
  Cost of raw N: a parent and child can both appear → overlapping regions →
  double-counted objects and a broken “disjoint” claim.
  Chosen: drop any node whose ancestor is also in N (keep the coarser cover node).
"""

from __future__ import annotations

from typing import List, Set

from label_trie import LabelTrie, TrieNode, ancestors, build_trie, prefix, region
from materialize import materialize
from predicates import Pred, filter_ids


def cont_search(trie: LabelTrie, f_q: frozenset) -> List[TrieNode]:
    """Alg 2 contSearch: nodes in I_{max label} whose prefix contains f_q."""
    # TODO: I[max(f_q)] nodes with f_q ⊆ prefix(u)
    raise NotImplementedError("cont_search")


def over_search(trie: LabelTrie, f_q: frozenset) -> List[TrieNode]:
    """Alg 2 overSearch: for each l in f_q, nodes in I_l with no other f_q labels in prefix."""
    # TODO: for each l in f_q: I[l] nodes whose prefix misses f_q\{l}
    raise NotImplementedError("over_search")


def strip_nested(nodes: List[TrieNode]) -> List[TrieNode]:
    """Drop u if any ancestor of u is also in the set (keep coarser)."""
    # TODO: drop u if any ancestor is also in the set
    raise NotImplementedError("strip_nested")


def complex_search(trie: LabelTrie, phi: Pred) -> List[TrieNode]:
    """Alg 2 complexSearch — recurse on ∧/∨, else cont/over."""
    # TODO: Alg 2: and/or recurse; else cont/over; then strip_nested
    raise NotImplementedError("complex_search")


def cover_object_set(nodes: List[TrieNode]) -> Set[str]:
    # TODO: union of region(u) for u in nodes
    raise NotImplementedError("cover_object_set")


def regions_disjoint(nodes: List[TrieNode]) -> bool:
    # TODO: running set intersection empty
    raise NotImplementedError("regions_disjoint")


def disjoint_cover(trie: LabelTrie, phi: Pred) -> List[TrieNode]:
    """Public entry: N such that regions partition O_Φ (on the toy corpus)."""
    # TODO: complex_search(trie, phi)
    raise NotImplementedError("disjoint_cover")


def _demo() -> None:
    t = build_trie()
    materialize(t)
    for name, phi in [
        ("cont12", ("cont", frozenset({1, 2}))),
        ("over45", ("over", frozenset({4, 5}))),
        ("and", ("and", ("cont", frozenset({1})), ("over", frozenset({4})))),
    ]:
        n = disjoint_cover(t, phi)
        cov = cover_object_set(n)
        gold = set(filter_ids(phi))
        print(name, "nodes", [u.node_id for u in n], "cover==gold", cov == gold,
              "disjoint", regions_disjoint(n))


if __name__ == "__main__":
    _demo()
