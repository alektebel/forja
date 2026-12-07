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
    # TODO: Counter over all object label sets
    raise NotImplementedError("label_frequencies")


def ordered_labels(f_o: Set[int] | frozenset, freq: Dict[int, int]) -> List[object]:
    """Frequency-desc, then label id ascending; append TERMINAL."""
    # TODO: sort by (-freq, label_id) then append TERMINAL
    raise NotImplementedError("ordered_labels")


def _new_node(label, parent, nodes: List[TrieNode]) -> TrieNode:
    n = TrieNode(label=label, parent=parent, node_id=f"n{len(nodes)}")
    nodes.append(n)
    return n


def build_trie(objects=OBJECTS) -> LabelTrie:
    """Insert every object; build inverted lists I_l."""
    # TODO: TrieInsert each object along ordered_labels; fill inverted[lab]
    raise NotImplementedError("build_trie")


def prefix(node: TrieNode) -> frozenset:
    """Ordinary labels on the path from root to node (exclude TERMINAL)."""
    # TODO: ordinary labels on path to root (skip TERMINAL)
    raise NotImplementedError("prefix")


def region(node: TrieNode) -> Set[str]:
    """Objects assigned to leaves in the subtree rooted at node."""
    # TODO: union of assigned sets in the subtree
    raise NotImplementedError("region")


def ancestors(node: TrieNode) -> List[TrieNode]:
    """Strict ancestors from parent up to root (inclusive of root)."""
    # TODO: parent chain up to root
    raise NotImplementedError("ancestors")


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
