"""
Frequency-ordered label trie — From Scratch
===========================================
Source: arXiv:2611.12539 Def 3.1, Alg 1 TrieInsert.

Root is unlabeled. Each object's labels are sorted by global frequency
(descending), then by label id, then the terminal `#` is appended. Ordinary
labels strictly increase in that rank order along every root-to-leaf path.
Object o is assigned to the terminal leaf; region(u) = objects in u's subtree.

DESIGN DECISION — order labels by frequency before insert, not by raw id?
  Alternatives: sort by label id only; keep the object's given iteration order.
  Cost of arbitrary order: two objects sharing {1,2} may take different paths
  and never share a prefix node — the trie stops being a filter index.
  Chosen: global (-frequency, label_id), matching the paper's frequency-ordered trie.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from world import OBJECTS, TERMINAL, labels_of


@dataclass
class TrieNode:
    label: object  # int or TERMINAL or None for root
    parent: Optional["TrieNode"] = None
    children: Dict[object, "TrieNode"] = field(default_factory=dict)
    # objects assigned exactly at this node (terminal leaves hold them)
    assigned: Set[str] = field(default_factory=set)
    # filled by materialize.py
    index_node: Optional["TrieNode"] = None
    graph: object = None
    heavy_child: Optional["TrieNode"] = None
    node_id: str = ""

    def __hash__(self) -> int:
        return hash(self.node_id)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, TrieNode) and self.node_id == other.node_id


@dataclass
class LabelTrie:
    root: TrieNode
    inverted: Dict[object, List[TrieNode]]  # label -> child nodes reached by that edge
    freq: Dict[int, int]
    rank: Dict[int, int]  # label -> sort rank (lower = more frequent)
    nodes: List[TrieNode]


def label_frequencies(objects=OBJECTS) -> Dict[int, int]:
    c: Counter = Counter()
    for oid in objects:
        c.update(labels_of(oid))
    return dict(c)


def ordered_labels(f_o: Set[int] | frozenset, freq: Dict[int, int]) -> List[object]:
    """Frequency-desc, then label id ascending; append TERMINAL."""
    labs = sorted(f_o, key=lambda lab: (-freq.get(lab, 0), lab))
    return labs + [TERMINAL]


def _new_node(label, parent, nodes: List[TrieNode]) -> TrieNode:
    n = TrieNode(label=label, parent=parent, node_id=f"n{len(nodes)}")
    nodes.append(n)
    return n


def build_trie(objects=OBJECTS) -> LabelTrie:
    """Insert every object; build inverted lists I_l."""
    freq = label_frequencies(objects)
    root = TrieNode(label=None, node_id="root")
    nodes: List[TrieNode] = [root]
    inverted: Dict[object, List[TrieNode]] = {}

    for oid in sorted(objects):
        seq = ordered_labels(labels_of(oid), freq)
        u = root
        for lab in seq:
            if lab not in u.children:
                child = _new_node(lab, u, nodes)
                u.children[lab] = child
                inverted.setdefault(lab, []).append(child)
            u = u.children[lab]
        u.assigned.add(oid)

    return LabelTrie(root=root, inverted=inverted, freq=freq, rank={}, nodes=nodes)


def prefix(node: TrieNode) -> frozenset:
    """Ordinary labels on the path from root to node (exclude TERMINAL)."""
    labs = []
    u = node
    while u is not None and u.label is not None:
        if u.label != TERMINAL:
            labs.append(u.label)
        u = u.parent
    return frozenset(labs)


def region(node: TrieNode) -> Set[str]:
    """Objects assigned to leaves in the subtree rooted at node."""
    out: Set[str] = set(node.assigned)
    stack = list(node.children.values())
    while stack:
        u = stack.pop()
        out |= u.assigned
        stack.extend(u.children.values())
    return out


def ancestors(node: TrieNode) -> List[TrieNode]:
    """Strict ancestors from parent up to root (inclusive of root)."""
    out = []
    u = node.parent
    while u is not None:
        out.append(u)
        u = u.parent
    return out


def _demo() -> None:
    t = build_trie()
    print("freq:", dict(sorted(t.freq.items())))
    print("n nodes:", len(t.nodes))
    # find a node with label 2
    for n in t.nodes:
        if n.label == 2:
            print("prefix(u_2):", sorted(prefix(n)), "region:", sorted(region(n)))
            break
    print("I_4 nodes:", len(t.inverted.get(4, [])))


if __name__ == "__main__":
    _demo()
