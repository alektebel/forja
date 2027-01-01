"""Writes ../lessons.json. Edit the rows here, then: python3 _build/lessons.py

A row: (file, target, title, tags, context, task, example, predict, hint 1, hint 2).
"""

import json
import pathlib

ROWS = [
    # --- exact.py
    ("exact.py", "dot", "Score two vectors", ["exact"],
     "A vector search compares a query with stored vectors thousands of times. The comparison is the dot "
     "product: multiply the numbers pairwise and add them up.",
     "Return the dot product of a and b. If they have different lengths, raise ValueError.",
     ">>> dot((1.0, 2.0), (3.0, 4.0))\n11.0",
     "zip((1, 0), (1, 0, 5)) gives how many pairs?",
     "zip stops at the shorter input without a word: check the lengths first.",
     "sum() over a generator of products is one line."),
    ("exact.py", "normalize", "Unit vectors, once", ["exact"],
     "Cosine similarity divides the dot product by both lengths: a square root per stored vector, per query. "
     "If every vector is scaled to length 1 when it is stored, the dot product is the cosine.",
     "Return v scaled to length 1, as a tuple. A vector of zeros has no direction: return it unchanged, "
     "with no division by zero.",
     ">>> normalize((0.0, 5.0))\n(0.0, 1.0)",
     "What is normalize((1.0, 1.0))?",
     "The length is the square root of the vector's dot product with itself.",
     "Divide each number by the length, unless the length is 0."),
    ("exact.py", "scan", "The exact top k", ["exact"],
     "Brute force scores the query against every vector and keeps the best. It is slow, and it is right: "
     "every faster index in this course is measured against it.",
     "vectors is a dict {key: vector}. Return the k best rows (key, score(query, vector)), best first. "
     "Equal scores keep the order the vectors were added. k larger than the dict returns all.",
     ">>> scan((1.0, 0.0), {'a': (0.0, 1.0), 'b': (1.0, 0.0)}, 1, dot)\n[('b', 1.0)]",
     "Two vectors tie at the top score: which comes first, and why must it be the same every run?",
     "Python's sort is stable: equal items keep their order.",
     "Sort on the score alone, descending, then cut at k."),
    ("exact.py", "recall_at_k", "Recall at k", ["eval"],
     "Is a search good? Count how much of the right answer it found. 'It looks right' is not a number.",
     "Return the share of the relevant keys that are among the first k retrieved keys. With no relevant keys "
     "at all, return 1.0 (nothing was missed).",
     ">>> recall_at_k(['a', 'b'], ['b', 'x', 'a'], 2)\n0.5",
     "One relevant key, found first, with k = 10: is recall 1.0 or 0.1?",
     "Divide by the number of relevant keys, not by k.",
     "Use sets: a key retrieved twice is found once."),
    ("exact.py", "mean_recall", "Recall over many queries", ["eval"],
     "One query proves little. An evaluation set is a list of queries, each with its own list of relevant keys.",
     "search(query, k) returns rows (key, score). Return the mean recall@k over the queries; gold[i] holds the "
     "relevant keys of queries[i].",
     ">>> mean_recall(lambda q, k: [(q, 1.0)], ['a', 'b'], [['a'], ['c']], 1)\n0.5",
     "Query 1 finds its only relevant key; query 2 finds 1 of its 4. What is the mean recall?",
     "zip the queries with their gold lists.",
     "recall_at_k wants the keys of the rows, without the scores."),
    ("exact.py", "exact_gold", "The gold is the exact answer", ["eval"],
     "For an approximate index the question is narrower: how much of the exact answer did it keep? The gold is "
     "then the exact top k of each query.",
     "Return one list per query: the keys of scan(query, vectors, k, score), without scores.",
     ">>> exact_gold({'a': (1.0,), 'b': (2.0,)}, [(1.0,)], 1, dot)\n[['b']]",
     "An approximate index returns the exact top 10 for a query. What is its recall against this gold?",
     "scan already does the work.",
     "Keep only the first item of each row."),
    # --- measure.py
    ("measure.py", "work_per_query", "Count the work", ["measure"],
     "A search's work is how many vectors it scores. world.Counted wraps the score function and counts each "
     "call in .calls, so the same number comes out on any machine.",
     "search(query, k) uses counted as its score. Set counted.calls to 0, run search once per query, and return "
     "the mean number of calls per query.",
     ">>> c = Counted(dot); s = lambda q, k: [c(q, q), c(q, q)]\n>>> work_per_query(s, [(1.0,), (2.0,)], 1, c)\n2.0",
     "An exact scan of 1,000 vectors: what work per query?",
     "Calls left over from before are not this search's work.",
     "Divide by the number of queries."),
    ("measure.py", "timed", "Time one call", ["measure"],
     "Work is the algorithm's cost; time is what a user waits, and it includes the interpreter. bench.py times "
     "builds and searches with a real clock; the checks use a pretend one.",
     "Read clock(), call fn() once, read clock() again. Return (what fn returned, the seconds between).",
     ">>> clock = Clock()\n>>> timed(lambda: clock.tick(3.0) or 'done', clock)\n('done', 3.0)",
     "If you read the clock only after fn(), what do you get?",
     "Two readings of the clock, one on each side of the call.",
     "Keep fn's result: the caller wants the built index, not only the time."),
    ("measure.py", "median_latency", "The median latency", ["measure"],
     "One slow query (the garbage collector, a cold cache) moves the mean. The median is what a typical query "
     "waits.",
     "Time search(query, k) once per query with timed, and return the median of the seconds.",
     ">>> clock = Clock()\n>>> median_latency(lambda q, k: clock.tick(q), [1.0, 9.0, 2.0], 5, clock)\n2.0",
     "Times 1, 2 and 90 ms: what are the mean and the median?",
     "statistics.median handles an even count too.",
     "timed wants a function with no arguments: wrap the call."),
    # --- kmeans.py
    ("kmeans.py", "squared_l2", "Squared distance", ["kmeans"],
     "k-means groups vectors by distance. Distances are only compared, so the square root can be left out: it "
     "does not change which is nearer.",
     "Return the sum of (x - y) squared over the pairs of numbers of a and b.",
     ">>> squared_l2((0.0, 0.0), (1.0, 2.0))\n5.0",
     "Which is nearer to (0, 0): (3, 0) or (2, 2)?",
     "Square each difference, then add.",
     "No square root at the end."),
    ("kmeans.py", "nearest", "The nearest centroid", ["kmeans"],
     "Each step of k-means gives every vector to its nearest centroid (the centre of a group). Ties must go "
     "the same way every run.",
     "Return the index of the centroid with the smallest squared_l2 to v. On a tie, the lowest index.",
     ">>> nearest((1.0, 1.0), [(5.0, 5.0), (0.0, 1.0)])\n1",
     "v is (0, 0); centroids (1, 0) and (-1, 0). Which index?",
     "Keep the best index so far, and replace it only when a centroid is strictly nearer.",
     "The largest dot product is not the nearest point."),
    ("kmeans.py", "update", "Move the centroids", ["kmeans"],
     "The other step of k-means moves each centroid to the mean of its vectors. A centroid can end up with no "
     "vectors, and the mean of nothing is 0 / 0.",
     "labels[i] is the centroid of vectors[i]. Return a new list of centroids (tuples): the mean of the vectors "
     "labelled j, or the old centroid j if none are.",
     ">>> update([(0.0,), (4.0,)], [1, 1], [(9.0,), (9.0,)])\n[(9.0,), (2.0,)]",
     "Centroid 2 has no vectors. What should its position be after the update?",
     "zip(*members) gives the numbers of one dimension together.",
     "An empty group keeps its old centroid."),
    ("kmeans.py", "weighted_pick", "A weighted draw", ["kmeans"],
     "k-means++ picks each new centroid at random, far points more likely. Drawing by weight: a uniform u in "
     "[0, 1) falls somewhere along the running total of the weights.",
     "Return the first index whose running total of weights is greater than u * sum(weights). A weight of 0 "
     "is then never picked. If none is, return the last index.",
     ">>> weighted_pick([1.0, 1.0, 2.0], 0.6)\n2",
     "weights [3, 1], u = 0.5: which index?",
     "Scale u by the total: the weights do not add up to 1.",
     "Greater than, not greater or equal: that is what skips a weight of 0."),
    ("kmeans.py", "plus_plus", "k-means++", ["kmeans"],
     "k random starting centroids can land two in one group and none in another. k-means++ draws each next "
     "centroid with probability proportional to its squared distance from the nearest one chosen.",
     "First centroid: vectors[rng.randrange(len(vectors))]. Then, until there are k: each vector's weight is its "
     "smallest squared_l2 to the chosen ones; add vectors[weighted_pick(weights, rng.random())]. Return tuples.",
     ">>> import random\n>>> plus_plus([(0.0,), (5.0,)], 2, random.Random(0))\n[(5.0,), (0.0,)]",
     "A vector already chosen: what weight does it get, and can it be drawn again?",
     "The weight uses the NEAREST chosen centroid, not the first.",
     "Call rng.random() once per new centroid."),
    ("kmeans.py", "kmeans", "Lloyd's iterations", ["kmeans"],
     "Now the whole of k-means: start from k-means++, then assign and update until nothing changes.",
     "Raise ValueError unless 1 <= k <= len(vectors). Start with plus_plus(vectors, k, random.Random(seed)) and "
     "label each vector with its nearest. Up to iters times: update, relabel, stop when labels do not change. "
     "Return (centroids, labels).",
     ">>> kmeans([(0.0,), (0.2,), (9.0,)], 2, seed=1)[1]\n[0, 0, 1]",
     "Why must the same seed give the same partition?",
     "After each update, compare the new labels with the old ones.",
     "iters = 0 returns the starting centroids and their labels."),
    # --- ivf.py
    ("ivf.py", "build_ivf", "Build the inverted lists", ["ivf"],
     "IVF (the inverted-file index of FAISS) cuts the vectors into nlist groups with k-means and keeps one list of "
     "keys per group. A search will open only a few lists.",
     "Run kmeans on the vectors (in insertion order) with nlist and seed. Return {'centroids': the centroids, "
     "'lists': one list per centroid, holding the keys labelled with it, in insertion order}.",
     ">>> build_ivf({'a': (0.0,), 'b': (9.0,)}, 2, seed=0)['lists']\n[['b'], ['a']]",
     "Each key appears in how many lists?",
     "The labels from kmeans line up with the keys, in order.",
     "Start with one empty list per centroid."),
    ("ivf.py", "probe", "Which lists to open", ["ivf"],
     "A query opens nprobe lists: the ones whose centroids are nearest to it. More lists find more, and cost more.",
     "Return the numbers of the nprobe centroids with the smallest squared_l2 to the query, nearest first; ties to "
     "the lower number. nprobe above the number of lists gives all. nprobe < 1: ValueError.",
     ">>> probe({'centroids': [(0.0,), (5.0,), (1.0,)], 'lists': []}, (2.0,), 2)\n[2, 0]",
     "Why is 'the first nprobe lists' wrong even when it passes a test with the query near list 0?",
     "Sort the list numbers by their centroid's distance, then by number.",
     "Slicing past the end of a list is safe."),
    ("ivf.py", "ivf_search", "Search the opened lists", ["ivf"],
     "The search scores only the vectors of the opened lists. One ranking over all of them, not the best of each "
     "list one after the other.",
     "Collect {key: vectors[key]} for the keys of the lists probe gives, and return scan of the query over them, "
     "with k and score.",
     ">>> ivf = {'centroids': [(0.0,), (9.0,)], 'lists': [['a'], ['b']]}\n"
     ">>> ivf_search(ivf, {'a': (1.0,), 'b': (8.0,)}, (7.0,), 1, 1, dot)\n[('b', 56.0)]",
     "nprobe = 1 opens list 0 with 30 vectors: how many scores does the search compute?",
     "Build one dict from every opened list.",
     "scan does the ranking."),
    ("ivf.py", "ivf_bytes", "What IVF costs in memory", ["ivf", "measure"],
     "An index is also bytes. Count them as C would store them: 4 bytes a float (float32), 4 bytes an id. "
     "FLOAT_BYTES and ID_BYTES are in measure.py.",
     "Return bytes per vector: the vector (dim floats), its id in a list, plus its share of the centroids "
     "(all centroid floats divided by the number of vectors).",
     ">>> ivf_bytes({'centroids': [(0.0, 0.0)], 'lists': [['a', 'b', 'c', 'd']]}, 2)\n14.0",
     "1,000 vectors of 16 floats in 16 lists: how many bytes a vector?",
     "The number of vectors is the total length of the lists.",
     "Centroids have dim floats each."),
    # --- tune.py
    ("tune.py", "frontier", "The frontier", ["tune"],
     "An approximate index has a dial (nprobe, later ef). Turned up, it finds more and works more. The frontier "
     "is recall and work for each setting.",
     "make_search(setting) returns a search(query, k). For each setting, in order, return a row {'setting', "
     "'recall': mean_recall against gold, 'work': work_per_query with counted}.",
     ">>> c = Counted(dot); make = lambda s: (lambda q, k: [('a', c(q, q))])\n"
     ">>> frontier(make, [1], [(1.0,)], [['a']], 1, c)\n[{'setting': 1, 'recall': 1.0, 'work': 1.0}]",
     "As nprobe grows to nlist, what must recall become?",
     "Make the search once per setting, and use it for both numbers.",
     "Keep the settings in the order they were given."),
    ("tune.py", "smallest_setting", "The smallest that is good enough", ["tune"],
     "Choose a setting: the smallest one that reaches the target recall. More only costs work.",
     "rows are frontier rows, in any order. Return the smallest setting whose recall is at least target. If none "
     "is, raise ValueError.",
     ">>> smallest_setting([{'setting': 3, 'recall': 0.9}, {'setting': 1, 'recall': 0.5}], 0.8)\n3",
     "No setting reaches the target. Why not return the largest?",
     "Filter first, then take the minimum.",
     "Reaching the target exactly counts."),
    ("tune.py", "tune_and_report", "Tune on one set, report on another", ["tune"],
     "The setting chosen on some queries does a bit worse on queries it never saw. Report both, so the gap is in "
     "the output.",
     "tune and held_out are (queries, gold) pairs. Choose the setting with frontier and smallest_setting on tune. "
     "Return {'setting', 'tune_recall', 'held_out_recall'}: its mean_recall on each set.",
     ">>> make = lambda s: (lambda q, k: [('a', 1.0)])\n"
     ">>> tune_and_report(make, [1], ([1], [['a']]), ([2], [['b']]), 1, 0.5, Counted(dot))['held_out_recall']\n0.0",
     "Which number would a paper that tuned on its test set print?",
     "The held-out set plays no part in the choice.",
     "Both recalls use the same chosen setting."),
    # --- hnsw.py
    ("hnsw.py", "draw_level", "Draw a level", ["hnsw"],
     "HNSW puts every node in layer 0 and a few in higher layers, fewer at each level: the top layers are a "
     "coarse map. A node's level is drawn once, at random.",
     "Return floor(-ln(u) / ln(M)) for u in (0, 1]. M <= 1 has no such distribution: raise ValueError.",
     ">>> draw_level(0.005, 10)\n2",
     "With M = 4, what share of the nodes are at level 1 or above?",
     "int() of a positive number rounds down.",
     "ln(1) is 0: check M before dividing."),
    ("hnsw.py", "connect", "Links go both ways", ["hnsw"],
     "The graph stores, for each node and layer, a set of neighbours: graph['links'][(key, layer)]. A link from "
     "a to b with no way back lets a walk in and not out.",
     "For each key in others, add other to key's links in layer, and key to other's. Create a set where there is "
     "none; keep what is there.",
     ">>> g = new_graph(4); connect(g, 'a', ['b'], 0)\n>>> neighbours(g, 'b', 0)\n['a']",
     "After connect(g, 'a', ['b'], 0), what are the neighbours of b in layer 1?",
     "dict.setdefault gives the set, creating it if needed.",
     "Two additions per pair."),
    ("hnsw.py", "prune", "Keep the closest neighbours", ["hnsw"],
     "A node gets new neighbours with every insertion. Past a cap, each hop would score too many. Keep the "
     "closest, and keep the graph undirected.",
     "If node has more than cap neighbours in layer, keep the cap with the highest score(node's vector, "
     "neighbour's vector). For each dropped one, remove the link from both ends.",
     ">>> g = new_graph(2); connect(g, 'n', ['a', 'b'], 0); g['vectors'].update(n=(0.0,), a=(1.0,), b=(5.0,))\n"
     ">>> prune(g, 'n', 0, 1, lambda x, y: -abs(x[0] - y[0])); neighbours(g, 'b', 0)\n[]",
     "n drops b. If b keeps its link to n, which walks still pass through n?",
     "neighbours() gives them sorted; sort again by score, best first.",
     "Change the sets in graph['links'], on both sides."),
    ("hnsw.py", "greedy", "The greedy walk", ["hnsw"],
     "In the upper layers the search only needs a good place to go down. Walk: look at the neighbours, go to the "
     "best if it beats where you are, stop when none does.",
     "From start in layer, move to the neighbour with the highest score(query, its vector) while it beats the "
     "current node's score. Return the key where you stop.",
     ">>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(2.0,))\n"
     ">>> greedy(g, (3.0,), 'a', 0, lambda x, y: -abs(x[0] - y[0]))\n'b'",
     "The walk stops at a node with no better neighbour. Is it the best node in the layer?",
     "Look at all neighbours before you move.",
     "Keep going until a full look changes nothing."),
    ("hnsw.py", "visit", "Visit new neighbours", ["hnsw"],
     "The wider walk in layer 0 must score each node once. It keeps a set of the nodes it has seen.",
     "Return [(score(query, vector), key)] for each neighbour of node in layer (sorted order) that is not in seen, "
     "and add each of them to seen.",
     ">>> g = new_graph(2); connect(g, 'a', ['b', 'c'], 0); g['vectors'].update(b=(1.0,), c=(2.0,))\n"
     ">>> visit(g, (1.0,), 'a', 0, {'a', 'b'}, dot)\n[(2.0, 'c')]",
     "Without adding to seen, how often is a node with 3 seen neighbours scored?",
     "neighbours() gives the keys in sorted order.",
     "The score comes first in each pair: it is what a heap sorts on."),
    ("hnsw.py", "search_layer", "A pool of ef", ["hnsw"],
     "The greedy walk stops at the first node with no better neighbour. HNSW keeps a pool of the ef best nodes "
     "seen, so a worse node can still lead somewhere better.",
     "Pool and to-do start as the entries. Take the best to-do; stop if the pool is full (ef) and it is worse than "
     "the pool's worst. Visit its neighbours; each that fits the pool joins both; trim the pool to ef. Return the "
     "pool as (key, score), best first.",
     ">>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(2.0,))\n"
     ">>> search_layer(g, (3.0,), ['a'], 2, 0, lambda x, y: -abs(x[0] - y[0]))\n[('b', -1.0), ('a', -3.0)]",
     "ef = 1 turns this into which walk you already wrote?",
     "Two heaps: the pool with its worst on top, the to-do with its best on top (negate the score).",
     "A neighbour fits if the pool is not full, or it beats the pool's worst."),
    ("hnsw.py", "link_layer", "Link a new node in one layer", ["hnsw"],
     "Inserting a node, in each of its layers: find its nearest nodes, link the closest, and prune the neighbours "
     "that now have too many links.",
     "cap is 2 * M in layer 0, M above. search_layer from entries with ef, using key's vector as the query. Take "
     "the best cap keys, connect them to key, prune each of them to cap. Return those keys, best first.",
     ">>> g = new_graph(1); g['vectors'].update(a=(0.0,), k=(1.0,))\n"
     ">>> link_layer(g, 'k', ['a'], 0, 4, lambda x, y: -abs(x[0] - y[0]))\n['a']",
     "Why does layer 0 allow twice as many links?",
     "M is in graph['M'].",
     "Prune the neighbours, not the new node: search_layer already kept it to the best."),
    ("hnsw.py", "insert", "Insert a node", ["hnsw"],
     "One insertion: store the vector and level, walk down from the entry point to the new node's level, then link "
     "it in every layer it shares with the graph.",
     "Store the vector (tuple) and level. First node: it is the entry; done. Else greedy from the entry down each "
     "layer above level; then from min(level, top) to 0, link_layer, its result is the next entries. A higher "
     "level becomes the entry.",
     ">>> g = new_graph(2); insert(g, 'a', (0.0,), 0, 8, dot); insert(g, 'b', (1.0,), 3, 8, dot)\n"
     ">>> g['entry'], neighbours(g, 'a', 0)\n('b', ['b'])",
     "A node at level 2 goes into a graph whose top is level 1. In which layers does it get links?",
     "top is the entry's level.",
     "range(top, level, -1) walks down and stops above level."),
    ("hnsw.py", "build_hnsw", "Build the graph", ["hnsw"],
     "Build = insert every vector in order, each at a level drawn from a seeded random generator, so the same "
     "seed builds the same graph.",
     "Start from new_graph(M) and rng = random.Random(seed). For each key, vector: insert at level "
     "draw_level(1.0 - rng.random(), M), with ef_construction and score. Return the graph.",
     ">>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot)\n>>> neighbours(g, 'a', 0)\n['b']",
     "Why 1.0 - rng.random() and not rng.random()?",
     "random() can return 0.0, and ln(0) fails.",
     "All the work is in insert."),
    ("hnsw.py", "hnsw_search", "Search the graph", ["hnsw"],
     "A search does what an insertion does without linking: greedy down the upper layers from the entry, then a "
     "pool of ef in layer 0.",
     "ef < k: raise ValueError. Empty graph: []. Else greedy from the entry from its level down to layer 1, then "
     "search_layer in layer 0 with ef. Return the first k rows.",
     ">>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot)\n>>> hnsw_search(g, (1.0,), 1, 4, dot)\n[('b', 2.0)]",
     "ef is 50 and k is 10. How many rows come back?",
     "The pool is ef wide; the answer is k long.",
     "range(level, 0, -1) stops before layer 0."),
    ("hnsw.py", "hnsw_bytes", "What HNSW costs in memory", ["hnsw", "measure"],
     "HNSW's speed is paid for in links: every node stores up to 2M neighbours in layer 0, more in the layers "
     "above.",
     "Return bytes per vector: dim floats (FLOAT_BYTES each) plus the node's share of all stored links "
     "(ID_BYTES each; every key in every set of graph['links'] counts).",
     ">>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(1.0,))\n"
     ">>> hnsw_bytes(g, 1)\n8.0",
     "M = 16 and 16 floats: roughly how many bytes a vector, against 64 for the vector alone?",
     "An undirected link is stored twice, once at each end.",
     "Divide by the number of vectors."),
    ("hnsw.py", "delete", "Delete with a tombstone", ["hnsw", "delete"],
     "Deleting a node by removing its links cuts the paths other nodes need, and recall drops without an error. "
     "A tombstone marks it deleted and leaves the graph alone.",
     "Add key to graph['deleted']. Leave its vector and links. A key not in the graph: raise KeyError.",
     ">>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot); delete(g, 'a')\n>>> g['deleted'], neighbours(g, 'b', 0)\n({'a'}, ['a'])",
     "A node in the middle of a chain is unlinked. What happens to the nodes behind it?",
     "The graph already has a 'deleted' set.",
     "Change nothing else."),
    ("hnsw.py", "search_alive", "Search past the tombstones", ["hnsw", "delete"],
     "Deleted nodes are still walked through, but must not be returned. If the best 6 are deleted, the top 5 has "
     "none left to give.",
     "d is the number of tombstones. Call hnsw_search with k + d and ef + d, drop the deleted keys, return the "
     "first k rows.",
     ">>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot); delete(g, 'b')\n>>> search_alive(g, (1.0,), 1, 1, dot)\n[('a', 1.0)]",
     "30% of the nodes are deleted. What happens to the cost of each search, and when would you rebuild?",
     "Widen both k and ef, or hnsw_search refuses.",
     "Filter the rows, then cut at k."),
    # --- quant.py
    ("quant.py", "fit_int8", "Fit a range per dimension", ["quant"],
     "int8 quantization stores each number as one byte, 0..255, instead of four. Each dimension gets its own "
     "range, from its smallest to its largest value.",
     "Return (lo, step) as tuples: lo is each dimension's smallest value, step its (largest - smallest) / 255, or "
     "1.0 where all values are equal.",
     ">>> fit_int8([(0.0, 2.0), (51.0, 2.0)])\n((0.0, 2.0), (0.2, 1.0))",
     "Why not one range for all dimensions?",
     "zip(*vectors) gives one dimension's values together.",
     "A step of 0 would make quantize divide by zero."),
    ("quant.py", "quantize", "Numbers to codes", ["quant"],
     "A vector added after the fit can fall outside the range. Cast to a byte, 256 wraps round to 0: the largest "
     "value becomes the smallest, with no error.",
     "Return a tuple of ints: round((x - lo) / step) for each number, clamped to 0..255.",
     ">>> quantize((0.5, 9.0), (0.0, 0.0), (0.25, 1.0))\n(2, 9)",
     "lo 0, step 1: what is the code of 300?",
     "round() gives the nearest int.",
     "min and max clamp."),
    ("quant.py", "dequantize", "Codes back to numbers", ["quant"],
     "To score a stored vector, turn its codes back into numbers. The result is close to the original, not equal: "
     "that is the price of 1 byte instead of 4.",
     "Return a tuple: lo + code * step for each code.",
     ">>> dequantize((2, 9), (0.0, 0.0), (0.25, 1.0))\n(0.5, 9.0)",
     "At most how far is a restored number from the original, inside the range?",
     "One zip over codes, lo and step.",
     "The inverse of quantize, without the rounding."),
    ("quant.py", "int8_search", "Search with an exact query", ["quant"],
     "The query is not stored, so it can stay exact. Quantizing it too adds a second error, and clamps its values "
     "to the data's range.",
     "index is int8_index(vectors): {'lo', 'step', 'codes'}. Restore every stored vector with dequantize and "
     "return scan of the exact query over them.",
     ">>> idx = int8_index({'a': (0.0,), 'b': (1.0,)})\n>>> int8_search(idx, (2.0,), 1, dot)\n[('b', 2.0)]",
     "The query has a value of 3 where the data spans 0..1. What does quantizing it do?",
     "Build {key: restored vector} and scan it.",
     "Do not touch the query."),
    # --- filters.py
    ("filters.py", "matches", "Match the metadata", ["filters"],
     "Users search inside a subset: only patents, only 2021. Each key has metadata like {'source': 'news', "
     "'year': 2021}; a filter where allows values per field.",
     "Return True if every field of where allows info's value: equal to it, or, when the allowed value is a set, "
     "list or tuple, one of its items. A missing field does not match.",
     ">>> matches({'year': 2020}, {'year': {2019, 2020}})\nTrue",
     "matches({'year': 2020}, {}) is True or False?",
     "All fields must agree.",
     "info.get(field) is None when the field is missing."),
    ("filters.py", "pre_filter_search", "Filter, then search", ["filters"],
     "Pre-filtering keeps only the matching vectors and searches those. It is exact, and costs one score per "
     "match.",
     "Return scan over only the vectors whose metadata (meta[key]) matches where, with k and score.",
     ">>> meta = {'a': {'s': 1}, 'b': {'s': 2}}\n>>> pre_filter_search((1.0,), {'a': (3.0,), 'b': (1.0,)}, meta, {'s': 2}, 1, dot)\n[('b', 1.0)]",
     "The filter matches 5% of a million vectors. How many scores does this search compute?",
     "A dict comprehension with a condition.",
     "scan does the rest."),
    ("filters.py", "post_filter_search", "Search, then filter", ["filters"],
     "Post-filtering asks the (approximate) index for the top k and drops what does not match. With a rare "
     "filter, the top k may hold none.",
     "Call search(query, k) once and return its rows whose key's metadata matches where.",
     ">>> meta = {'a': {'s': 1}, 'b': {'s': 2}}\n>>> post_filter_search(lambda q, k: [('a', 3.0), ('b', 1.0)][:k], meta, {'s': 2}, 0, 1)\n[]",
     "1 vector in 20 matches. You ask for the top 10. How many rows do you expect back?",
     "The first item of each row is the key.",
     "Ask for k, no more: the next stage widens."),
    ("filters.py", "overfetch_search", "Ask again for more", ["filters"],
     "The usual repair of post-filtering: ask for more rows until enough match. Its cost grows as the filter "
     "gets rarer.",
     "Post-filter with fetch = k. While fewer than k rows match and fetch < n, double fetch and ask again. Return "
     "the first k matching rows.",
     ">>> meta = {'a': {'s': 1}, 'b': {'s': 2}}\n>>> overfetch_search(lambda q, k: [('a', 3.0), ('b', 1.0)][:k], meta, {'s': 2}, 0, 1, 2)\n[('b', 1.0)]",
     "Only 2 of 100 vectors match and k = 5. What fetch sizes are asked for, and how many rows come back?",
     "post_filter_search does one round.",
     "n is the number of vectors: asking for more cannot help."),
    # --- compare.py
    ("compare.py", "choose", "Choose at equal recall", ["compare"],
     "Each index, tuned to a target recall, gives a row: name, recall, work, bytes. Compare only rows that reach "
     "the floor; a fast index that misses half the answer is not fast.",
     "Return the name of the row with the smallest row[by] among rows with recall >= floor; on a tie, the name "
     "that sorts first. None reaches it: ValueError.",
     ">>> choose([{'name': 'a', 'recall': 0.5, 'work': 1}, {'name': 'b', 'recall': 0.9, 'work': 9}], 0.8, 'work')\n'b'",
     "int8 needs 16 bytes at recall 0.85; HNSW 120 bytes at 0.97. With a floor of 0.9 and by = 'bytes', which?",
     "Filter by recall first.",
     "min with a key can compare a pair: the cost, then the name."),
]


def main():
    out = []
    for i, (file, target, title, tags, context, task, example, predict, h1, h2) in enumerate(ROWS, 1):
        out.append({"id": i, "file": file, "title": title, "target": target, "optional": False, "tags": tags,
                    "context": context, "task": task, "example": example, "predict": predict, "hints": [h1, h2]})
    path = pathlib.Path(__file__).resolve().parent.parent / "lessons.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(out)} lessons written to {path.name}")


if __name__ == "__main__":
    main()
