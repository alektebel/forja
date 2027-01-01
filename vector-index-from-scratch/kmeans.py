"""k-means: the partition an inverted-file index (IVF) scans a few parts of.

Lloyd's algorithm: give each vector to its nearest centroid, move each centroid to the
mean of its vectors, repeat until nothing moves. Seeded with k-means++ (Arthur and
Vassilvitskii, 2007).

DESIGN DECISION — where do the first centroids come from?
  k random vectors can land two in one cluster and none in another, and Lloyd's
  iterations rarely repair that. CHOSEN: k-means++, where each next centroid is drawn
  with probability proportional to its squared distance from the nearest one chosen.

DESIGN DECISION — seeded, or not?
  An unseeded partition changes every run, and so does every recall number measured on
  it: you cannot tell a better nprobe from a luckier draw. CHOSEN: every draw comes from
  random.Random(seed).

DESIGN DECISION — what happens to an empty cluster?
  The mean of nothing is 0 / 0. CHOSEN: an empty cluster keeps its old centroid, never a NaN.
"""

import random


def squared_l2(a, b):
    """The squared Euclidean distance between two vectors."""
    # TODO: stage 10: Squared distance
    raise NotImplementedError("squared_l2")


def nearest(v, centroids):
    """The index of the centroid nearest to v; ties go to the lowest index."""
    # TODO: stage 11: The nearest centroid
    raise NotImplementedError("nearest")


def update(vectors, labels, centroids):
    """New centroids: the mean of the vectors labelled j, or the old centroid j if none are."""
    # TODO: stage 12: Move the centroids
    raise NotImplementedError("update")


def weighted_pick(weights, u):
    """The first index where the running total of weights reaches u * total (0 <= u < 1)."""
    # TODO: stage 13: A weighted draw
    raise NotImplementedError("weighted_pick")


def plus_plus(vectors, k, rng):
    """k starting centroids: one at random, then each drawn by squared distance (k-means++)."""
    # TODO: stage 14: k-means++
    raise NotImplementedError("plus_plus")


def kmeans(vectors, k, seed, iters=20):
    """(centroids, labels) after Lloyd's iterations from a k-means++ start."""
    # TODO: stage 15: Lloyd's iterations
    raise NotImplementedError("kmeans")


if __name__ == "__main__":
    import world
    vectors = list(world.corpus(400, 8, 4, seed=2).values())
    centroids, labels = kmeans(vectors, 4, seed=0)
    print("cluster sizes:", [labels.count(j) for j in range(4)])
