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
    if M <= 1:
        raise ValueError(f"M={M}: levels are drawn with 1 / ln(M), so M must be at least 2")
    return int(-math.log(u) / math.log(M))


def connect(graph, key, others, layer):
    """Link key with each of others in layer, both ways."""
    for other in others:
        graph["links"].setdefault((key, layer), set()).add(other)
        graph["links"].setdefault((other, layer), set()).add(key)


def prune(graph, node, layer, cap, score):
    """Keep the cap neighbours closest to node; drop the others, both ways."""
    vec = graph["vectors"][node]
    ranked = sorted(neighbours(graph, node, layer), key=lambda j: -score(vec, graph["vectors"][j]))
    for dropped in ranked[cap:]:
        graph["links"][(node, layer)].discard(dropped)
        graph["links"][(dropped, layer)].discard(node)


def greedy(graph, query, start, layer, score):
    """From start, move to the best-scoring neighbour while that improves; return the key."""
    best, best_score = start, score(query, graph["vectors"][start])
    moved = True
    while moved:
        moved = False
        for j in neighbours(graph, best, layer):
            s = score(query, graph["vectors"][j])
            if s > best_score:
                best, best_score, moved = j, s, True
    return best


def visit(graph, query, node, layer, seen, score):
    """[(score, key)] for node's neighbours not in seen; adds them to seen."""
    found = []
    for j in neighbours(graph, node, layer):
        if j not in seen:
            seen.add(j)
            found.append((score(query, graph["vectors"][j]), j))
    return found


def search_layer(graph, query, entries, ef, layer, score):
    """The ef best (key, score) rows the walk sees from entries in one layer, best first."""
    seen = set(entries)
    pool = [(score(query, graph["vectors"][e]), e) for e in seen]
    heapq.heapify(pool)                               # the worst of the pool on top
    todo = [(-s, e) for s, e in pool]
    heapq.heapify(todo)                               # the best not yet expanded on top
    while todo:
        minus, node = heapq.heappop(todo)
        if len(pool) >= ef and -minus < pool[0][0]:
            break
        for s, j in visit(graph, query, node, layer, seen, score):
            if len(pool) < ef or s > pool[0][0]:
                heapq.heappush(todo, (-s, j))
                heapq.heappush(pool, (s, j))
                if len(pool) > ef:
                    heapq.heappop(pool)
    return sorted(((e, s) for s, e in pool), key=lambda row: (-row[1], row[0]))


def link_layer(graph, key, entries, layer, ef, score):
    """Find key's nearest nodes in layer, link the best cap of them, prune them; return those keys."""
    cap = 2 * graph["M"] if layer == 0 else graph["M"]
    found = search_layer(graph, graph["vectors"][key], entries, ef, layer, score)
    chosen = [j for j, _ in found[:cap]]
    connect(graph, key, chosen, layer)
    for j in chosen:
        prune(graph, j, layer, cap, score)
    return chosen


def insert(graph, key, vector, level, ef, score):
    """Add one node at `level`: walk down from the entry, link it in each of its layers."""
    graph["vectors"][key], graph["levels"][key] = tuple(vector), level
    entry = graph["entry"]
    if entry is None:
        graph["entry"] = key
        return
    top = graph["levels"][entry]
    for layer in range(top, level, -1):
        entry = greedy(graph, vector, entry, layer, score)
    entries = [entry]
    for layer in range(min(level, top), -1, -1):
        entries = link_layer(graph, key, entries, layer, ef, score)
    if level > top:
        graph["entry"] = key


def build_hnsw(vectors, M, seed, score, ef_construction=32):
    """A graph with every vector inserted in order, levels drawn from random.Random(seed)."""
    graph = new_graph(M)
    rng = random.Random(seed)
    for key, vector in vectors.items():
        insert(graph, key, vector, draw_level(1.0 - rng.random(), M), ef_construction, score)
    return graph


def hnsw_search(graph, query, k, ef, score):
    """The k best (key, score) rows: greedy down to layer 1, then a pool of ef in layer 0."""
    if ef < k:
        raise ValueError(f"ef={ef} is the pool width; it cannot hold k={k} results")
    entry = graph["entry"]
    if entry is None:
        return []
    for layer in range(graph["levels"][entry], 0, -1):
        entry = greedy(graph, query, entry, layer, score)
    return search_layer(graph, query, [entry], ef, 0, score)[:k]


def hnsw_bytes(graph, dim):
    """Bytes per vector: the vector as float32 and its share of the links as int32."""
    links = sum(len(s) for s in graph["links"].values())
    return dim * FLOAT_BYTES + links * ID_BYTES / len(graph["vectors"])


def delete(graph, key):
    """Mark key deleted (a tombstone); its links stay."""
    if key not in graph["vectors"]:
        raise KeyError(key)
    graph["deleted"].add(key)


def search_alive(graph, query, k, ef, score):
    """hnsw_search without deleted keys: widen k and ef by the number of tombstones."""
    dead = len(graph["deleted"])
    rows = hnsw_search(graph, query, k + dead, ef + dead, score)
    return [row for row in rows if row[0] not in graph["deleted"]][:k]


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
