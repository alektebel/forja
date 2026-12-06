"""RoPE, then 3D RoPE: rotate query and key so attention sees relative position.

DESIGN DECISION — split the head, one axis per slice.
A video token has three coordinates. 3D RoPE (as in Wan) cuts each head's
dimensions into three slices and rotates the first by t, the second by row,
the third by col. The dot product of two rotated vectors then depends only on
the difference of their positions, on every axis at once.
"""

import math

from tensor import dot


def rope_angles(pos, dim, base=10000.0):
    """dim / 2 angles: pos * base ** (-2i / dim). Raise ValueError for odd dim."""
    if dim % 2:
        raise ValueError("RoPE needs an even dimension")
    return [pos * base ** (-2.0 * i / dim) for i in range(dim // 2)]


def rotate(vec, angles):
    """Rotate each pair (vec[2i], vec[2i+1]) by angles[i].

    Raise ValueError unless len(vec) == 2 * len(angles).
    """
    if len(vec) != 2 * len(angles):
        raise ValueError("vector and angles do not match")
    out = []
    for i, a in enumerate(angles):
        x, y = vec[2 * i], vec[2 * i + 1]
        out += [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]
    return out


def rope_3d(vec, pos, split):
    """Rotate slice k of vec (length split[k]) by RoPE at position pos[k].

    Raise ValueError unless sum(split) == len(vec).
    """
    if sum(split) != len(vec):
        raise ValueError("split does not cover the vector")
    out, start = [], 0
    for p, d in zip(pos, split, strict=True):
        out += rotate(vec[start:start + d], rope_angles(p, d))
        start += d
    return out


def score(q, k, pos_q, pos_k, split):
    """The attention logit after 3D RoPE: dot(rope_3d(q), rope_3d(k))."""
    return dot(rope_3d(q, pos_q, split), rope_3d(k, pos_k, split))
