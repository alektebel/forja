"""IVF, the inverted-file index: scan only the clusters nearest to the query.

k-means cuts the vectors into `nlist` lists. A search ranks the centroids by distance to
the query, opens the `nprobe` nearest lists, and scores only their vectors. The FAISS
IndexIVFFlat works this way.

An IVF index here is a dict:
    {"centroids": [tuple, ...], "lists": [[key, ...], ...]}
lists[j] holds the keys whose nearest centroid is j, in insertion order.

DESIGN DECISION — which lists does a search open?
  The first nprobe lists by number is quick to write and wrong: a query far from list 0
  still opens list 0. CHOSEN: the nprobe centroids nearest to the query.

DESIGN DECISION — one ranking, or one per list?
  Taking each list's best rows and putting them one after the other is sorted only when
  the lists do not interleave. CHOSEN: score every vector of the opened lists, then rank
  them all together, once.

DESIGN DECISION — what does nprobe above nlist mean?
  CHOSEN: all lists, which is the exact answer. nprobe below 1 opens nothing: refused.
"""

from exact import scan
from kmeans import kmeans, squared_l2
from measure import FLOAT_BYTES, ID_BYTES


def build_ivf(vectors, nlist, seed):
    """{"centroids", "lists"}: k-means on the vectors, and the keys of each cluster."""
    # TODO: stage 16: Build the inverted lists
    raise NotImplementedError("build_ivf")


def probe(ivf, query, nprobe):
    """The numbers of the nprobe lists whose centroids are nearest to the query."""
    # TODO: stage 17: Which lists to open
    raise NotImplementedError("probe")


def ivf_search(ivf, vectors, query, k, nprobe, score):
    """The k best (key, score) rows among the vectors of the nprobe nearest lists."""
    # TODO: stage 18: Search the opened lists
    raise NotImplementedError("ivf_search")


def ivf_bytes(ivf, dim):
    """Bytes per vector: the vector, its id in a list, and its share of the centroids."""
    # TODO: stage 19: What IVF costs in memory
    raise NotImplementedError("ivf_bytes")


if __name__ == "__main__":
    import world
    from exact import dot, exact_gold, mean_recall
    vectors = world.corpus(1000, 16, 20, seed=3)
    qs = world.queries(30, 16, 20, seed=3)
    ivf = build_ivf(vectors, 16, seed=0)
    gold = exact_gold(vectors, qs, 10, dot)
    for nprobe in (1, 2, 4, 8, 16):
        r = mean_recall(lambda q, k: ivf_search(ivf, vectors, q, k, nprobe, dot), qs, gold, 10)
        print(f"nprobe {nprobe:2}: recall@10 {r:.3f}")
    print("bytes per vector:", ivf_bytes(ivf, 16))
