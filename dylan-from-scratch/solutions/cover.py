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
    if not f_q:
        return []
    l_max = max(f_q)
    n: List[TrieNode] = []
    for u in trie.inverted.get(l_max, []):
        if f_q <= prefix(u):
            n.append(u)
    return n


def over_search(trie: LabelTrie, f_q: frozenset) -> List[TrieNode]:
    """Alg 2 overSearch: for each l in f_q, nodes in I_l with no other f_q labels in prefix."""
    n: List[TrieNode] = []
    for lab in f_q:
        rest = f_q - {lab}
        for u in trie.inverted.get(lab, []):
            if prefix(u).isdisjoint(rest):
                n.append(u)
    return n


def strip_nested(nodes: List[TrieNode]) -> List[TrieNode]:
    """Drop u if any ancestor of u is also in the set (keep coarser)."""
    s = set(nodes)
    out = []
    for u in nodes:
        if any(a in s for a in ancestors(u)):
            continue
        out.append(u)
    # stable unique by node_id
    seen = set()
    uniq = []
    for u in out:
        if u.node_id in seen:
            continue
        seen.add(u.node_id)
        uniq.append(u)
    return uniq


def complex_search(trie: LabelTrie, phi: Pred) -> List[TrieNode]:
    """Alg 2 complexSearch — recurse on ∧/∨, else cont/over."""
    kind = phi[0]
    if kind == "and":
        n0 = complex_search(trie, phi[1])
        n1 = complex_search(trie, phi[2])
        s0, s1 = set(n0), set(n1)
        out: List[TrieNode] = []
        for i, ni in ((0, n0), (1, n1)):
            other = s1 if i == 0 else s0
            for u in ni:
                au = {u, *ancestors(u)}
                if au & other:
                    out.append(u)
        return strip_nested(out)
    if kind == "or":
        n0 = complex_search(trie, phi[1])
        n1 = complex_search(trie, phi[2])
        s0, s1 = set(n0), set(n1)
        out = []
        for i, ni in ((0, n0), (1, n1)):
            other = s1 if i == 0 else s0
            for u in ni:
                au = set(ancestors(u))
                if not (au & other):
                    out.append(u)
        return strip_nested(out)
    if kind == "cont":
        return strip_nested(cont_search(trie, phi[1]))
    if kind == "over":
        return strip_nested(over_search(trie, phi[1]))
    raise ValueError(f"unknown phi {kind!r}")


def cover_object_set(nodes: List[TrieNode]) -> Set[str]:
    out: Set[str] = set()
    for u in nodes:
        out |= region(u)
    return out


def regions_disjoint(nodes: List[TrieNode]) -> bool:
    seen: Set[str] = set()
    for u in nodes:
        r = region(u)
        if seen & r:
            return False
        seen |= r
    return True


def disjoint_cover(trie: LabelTrie, phi: Pred) -> List[TrieNode]:
    """Public entry: N such that regions partition O_Φ (on the toy corpus)."""
    return complex_search(trie, phi)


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
