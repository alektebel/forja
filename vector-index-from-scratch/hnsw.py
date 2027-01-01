"""HNSW: a graph of near neighbours, in layers, walked from the top (Malkov and Yashunin, 2016).

Every vector is a node. Each node gets a level drawn at random: all nodes are in layer 0,
fewer in layer 1, fewer still above. A search starts at the single entry point at the top,
walks greedily down to layer 0, and there explores with a pool of the ef best nodes seen.

A graph here is a dict (new_graph makes an empty one):
    {"M": M, "vectors": {key: vector}, "levels": {key: level},
     "links": {(key, layer): set of keys}, "entry": key or None, "deleted": set of keys}

DESIGN DECISION — links one way, or both ways?
  A link from a to b only lets the walk go from a to b. If the walk can get in and not out,
  what it finds depends on where it came in. CHOSEN: every link is added both ways, and a
  link pruned away is removed both ways, so the graph stays undirected.

DESIGN DECISION — how many neighbours?
  More links find more, and cost memory and a score per link at every hop. CHOSEN: at most
  M per node in the upper layers and 2 * M in layer 0, as in the paper; the closest are kept.

DESIGN DECISION — what is ef?
  ef is not the number of results. It is the width of the pool the walk keeps while it
  explores: the ef best nodes it has seen. CHOSEN: refuse ef < k, because a pool narrower
  than the answer cannot hold the answer. The result is the k best of the pool, not the
  node where the walk stopped.

DESIGN DECISION — how is a node deleted?
  Removing its links is what everyone writes first. It cuts the paths other nodes need,
  and recall drops with no error. CHOSEN: a tombstone. The node stays in the graph as a
  stepping stone; a search walks through it and never returns it. Each tombstone widens the
  search by one, so the cost is visible, and a real system rebuilds when they pile up.
"""

import heapq
import math
import random

from measure import FLOAT_BYTES, ID_BYTES


def new_graph(M):
    """An empty graph. (Given.)"""
    return {"M": M, "vectors": {}, "levels": {}, "links": {}, "entry": None, "deleted": set()}


def neighbours(graph, key, layer):
    """The keys linked to `key` in `layer`, sorted. (Given.)"""
    return sorted(graph["links"].get((key, layer), ()))


def draw_level(u, M):
    """The level of a new node, from a uniform u in (0, 1]: floor(-ln(u) / ln(M))."""
    # TODO: stage 23: Draw a level
    raise NotImplementedError("draw_level")


def connect(graph, key, others, layer):
    """Link key with each of others in layer, both ways."""
    # TODO: stage 24: Links go both ways
    raise NotImplementedError("connect")


def prune(graph, node, layer, cap, score):
    """Keep the cap neighbours closest to node; drop the others, both ways."""
    # TODO: stage 25: Keep the closest neighbours
    raise NotImplementedError("prune")


def greedy(graph, query, start, layer, score):
    """From start, move to the best-scoring neighbour while that improves; return the key."""
    # TODO: stage 26: The greedy walk
    raise NotImplementedError("greedy")


def visit(graph, query, node, layer, seen, score):
    """[(score, key)] for node's neighbours not in seen; adds them to seen."""
    # TODO: stage 27: Visit new neighbours
    raise NotImplementedError("visit")


def search_layer(graph, query, entries, ef, layer, score):
    """The ef best (key, score) rows the walk sees from entries in one layer, best first."""
    # TODO: stage 28: A pool of ef
    raise NotImplementedError("search_layer")


def link_layer(graph, key, entries, layer, ef, score):
    """Find key's nearest nodes in layer, link the best cap of them, prune them; return those keys."""
    # TODO: stage 29: Link a new node in one layer
    raise NotImplementedError("link_layer")


def insert(graph, key, vector, level, ef, score):
    """Add one node at `level`: walk down from the entry, link it in each of its layers."""
    # TODO: stage 30: Insert a node
    raise NotImplementedError("insert")


def build_hnsw(vectors, M, seed, score, ef_construction=32):
    """A graph with every vector inserted in order, levels drawn from random.Random(seed)."""
    # TODO: stage 31: Build the graph
    raise NotImplementedError("build_hnsw")


def hnsw_search(graph, query, k, ef, score):
    """The k best (key, score) rows: greedy down to layer 1, then a pool of ef in layer 0."""
    # TODO: stage 32: Search the graph
    raise NotImplementedError("hnsw_search")


def hnsw_bytes(graph, dim):
    """Bytes per vector: the vector as float32 and its share of the links as int32."""
    # TODO: stage 33: What HNSW costs in memory
    raise NotImplementedError("hnsw_bytes")


def delete(graph, key):
    """Mark key deleted (a tombstone); its links stay."""
    # TODO: stage 34: Delete with a tombstone
    raise NotImplementedError("delete")


def search_alive(graph, query, k, ef, score):
    """hnsw_search without deleted keys: widen k and ef by the number of tombstones."""
    # TODO: stage 35: Search past the tombstones
    raise NotImplementedError("search_alive")


if __name__ == "__main__":
    import world
    from exact import dot, exact_gold, mean_recall
    vectors = world.corpus(1000, 16, 20, seed=3)
    qs = world.queries(30, 16, 20, seed=3)
    graph = build_hnsw(vectors, 8, 0, dot)
    gold = exact_gold(vectors, qs, 10, dot)
    for ef in (10, 20, 40, 80):
        r = mean_recall(lambda q, k: hnsw_search(graph, q, k, ef, dot), qs, gold, 10)
        print(f"ef {ef:3}: recall@10 {r:.3f}")
    print("bytes per vector:", round(hnsw_bytes(graph, 16), 1))
