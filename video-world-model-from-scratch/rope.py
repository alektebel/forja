"""RoPE, then 3D RoPE: rotate query and key so attention sees relative position.

DESIGN DECISION — split the head, one axis per slice.
A video token has three coordinates. 3D RoPE (as in Wan) cuts each head's
dimensions into three slices and rotates the first by t, the second by row,
the third by col. The dot product of two rotated vectors then depends only on
the difference of their positions, on every axis at once.
"""



def rope_angles(pos, dim, base=10000.0):
    """dim / 2 angles: pos * base ** (-2i / dim). Raise ValueError for odd dim."""
    raise NotImplementedError("stage 14")


def rotate(vec, angles):
    """Rotate each pair (vec[2i], vec[2i+1]) by angles[i].

    Raise ValueError unless len(vec) == 2 * len(angles).
    """
    raise NotImplementedError("stage 15")


def rope_3d(vec, pos, split):
    """Rotate slice k of vec (length split[k]) by RoPE at position pos[k].

    Raise ValueError unless sum(split) == len(vec).
    """
    raise NotImplementedError("stage 16")


def score(q, k, pos_q, pos_k, split):
    """The attention logit after 3D RoPE: dot(rope_3d(q), rope_3d(k))."""
    raise NotImplementedError("stage 17")
