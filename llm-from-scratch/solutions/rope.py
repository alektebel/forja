"""
Rotary positions: tell attention where each token is by rotating it.

Attention alone cannot tell "dog bites man" from "man bites dog". Rotating queries and
keys by an angle that grows with position fixes that, and the dot product of two
rotated vectors depends only on how far apart they are.

DESIGN DECISION — add a position vector, or rotate?
  CHOSEN: rotate. The length of the vector does not change, and distance is what the
  score sees. Pairs are neighbours: (0, 1), (2, 3), ...
"""

import math
from typing import List


def angles(pos: int, size: int, base: float = 10000.0) -> List[float]:
    """One angle per pair: pair i turns by pos * base ** (-2 * i / size)."""
    return [pos * base ** (-2 * i / size) for i in range(size // 2)]


def rotate(vec: List[float], pos: int) -> List[float]:
    """Turn each pair (x, y) of `vec` counter-clockwise by its angle at `pos`.

    Returns a new list.
    """
    out = []
    for i, a in enumerate(angles(pos, len(vec))):
        x, y = vec[2 * i], vec[2 * i + 1]
        out += [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]
    return out


if __name__ == "__main__":
    q, k = [1.0, 2.0, 3.0, 4.0], [0.5, -1.0, 2.0, 0.0]
    for p in (0, 10, 100):
        print(p, round(sum(a * b for a, b in zip(rotate(q, p), rotate(k, p + 3))), 6))
