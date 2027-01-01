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
    return sum((x - y) ** 2 for x, y in zip(a, b))


def nearest(v, centroids):
    """The index of the centroid nearest to v; ties go to the lowest index."""
    best = 0
    for j in range(1, len(centroids)):
        if squared_l2(v, centroids[j]) < squared_l2(v, centroids[best]):
            best = j
    return best


def update(vectors, labels, centroids):
    """New centroids: the mean of the vectors labelled j, or the old centroid j if none are."""
    out = []
    for j, old in enumerate(centroids):
        members = [v for v, label in zip(vectors, labels) if label == j]
        if not members:
            out.append(tuple(old))
        else:
            out.append(tuple(sum(xs) / len(members) for xs in zip(*members)))
    return out


def weighted_pick(weights, u):
    """The first index where the running total of weights reaches u * total (0 <= u < 1)."""
    target = u * sum(weights)
    total = 0.0
    for i, w in enumerate(weights):
        total += w
        if total > target:
            return i
    return len(weights) - 1


def plus_plus(vectors, k, rng):
    """k starting centroids: one at random, then each drawn by squared distance (k-means++)."""
    picked = [vectors[rng.randrange(len(vectors))]]
    while len(picked) < k:
        weights = [min(squared_l2(v, c) for c in picked) for v in vectors]
        picked.append(vectors[weighted_pick(weights, rng.random())])
    return [tuple(c) for c in picked]


def kmeans(vectors, k, seed, iters=20):
    """(centroids, labels) after Lloyd's iterations from a k-means++ start."""
    if not 1 <= k <= len(vectors):
        raise ValueError(f"k={k} clusters is impossible for {len(vectors)} vectors")
    centroids = plus_plus(vectors, k, random.Random(seed))
    labels = [nearest(v, centroids) for v in vectors]
    for _ in range(iters):
        centroids = update(vectors, labels, centroids)
        new = [nearest(v, centroids) for v in vectors]
        if new == labels:
            break
        labels = new
    return centroids, labels


if __name__ == "__main__":
    import world
    vectors = list(world.corpus(400, 8, 4, seed=2).values())
    centroids, labels = kmeans(vectors, 4, seed=0)
    print("cluster sizes:", [labels.count(j) for j in range(4)])
