"""The provided world: vectors, queries, metadata and a work counter. Not an exercise.

Everything is made from a seed, so every number in this course can be made again.

    corpus(n, dim, groups, seed)   n unit vectors in `groups` loose clusters: {key: tuple}
    queries(n, dim, groups, seed)  query vectors drawn near the same clusters: [tuple]
    metadata(keys, seed)           {key: {"source": ..., "year": ...}}, one source is rare
    Counted(score)                 a score function that counts its calls in .calls

A vector is a tuple of floats. A set of vectors is a dict {key: vector}; its insertion
order is the order the vectors were added, and the order ties are broken in.
"""

import math
import random

SOURCES = ("wiki", "news", "forum", "patent")      # "patent" is the rare one, about 5%


def unit(v):
    """v scaled to length 1 (a zero vector stays zero)."""
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v) if n else tuple(v)


def _centres(dim, groups, seed):
    rng = random.Random(seed * 7919 + 1)
    return [unit([rng.gauss(0.0, 1.0) for _ in range(dim)]) for _ in range(groups)]


def corpus(n, dim, groups, seed, spread=1.2):
    """n unit vectors around `groups` centres: {"v0": (...), "v1": (...), ...}."""
    rng = random.Random(seed)
    centres = _centres(dim, groups, seed)
    out = {}
    for i in range(n):
        c = centres[i % groups]
        out[f"v{i}"] = unit([x + rng.gauss(0.0, spread / math.sqrt(dim))
                             for x in c])
    return out


def queries(n, dim, groups, seed, spread=1.2):
    """n query vectors near the same centres as corpus(..., seed) (not members of it)."""
    rng = random.Random(seed + 104729)
    centres = _centres(dim, groups, seed)
    return [unit([x + rng.gauss(0.0, spread / math.sqrt(dim))
                  for x in centres[rng.randrange(groups)]]) for _ in range(n)]


def metadata(keys, seed):
    """{key: {"source": s, "year": y}}; source "patent" is rare (1 in 20)."""
    rng = random.Random(seed + 31)
    out = {}
    for key in keys:
        u = rng.random()
        source = "patent" if u < 0.05 else SOURCES[int((u - 0.05) / 0.95 * 3)]
        out[key] = {"source": source, "year": 2018 + rng.randrange(7)}
    return out


class Counted:
    """Wraps a score function and counts how often it is called: the work of a search."""

    def __init__(self, score):
        self.score, self.calls = score, 0

    def __call__(self, a, b):
        self.calls += 1
        return self.score(a, b)


class Clock:
    """A pretend clock for the checks: each call to tick(s) moves time on by s seconds."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def tick(self, seconds):
        self.now += seconds
