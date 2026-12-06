"""Latent actions: recover the controls from video that has no labels.

DESIGN DECISION — judge the codes afterwards, not during.
Genie (Bruce et al. 2024) learns a small discrete action code from pairs of
frames, with no controller data. Here the "encoder" is the sprite's motion and
the codebook is given; the lesson is the audit. A latent code only has a name
once you compare it with real actions, and a blocked move (walking into a
wall) looks exactly like doing nothing.
"""

from fractions import Fraction

from tensor import sub
from vq import nearest
from world import SIZE


def centroid(frame):
    """Mass-weighted (row, col) of a flattened SIZE x SIZE frame.

    Raise ValueError for a frame with no mass.
    """
    total = sum(frame)
    if total == 0:
        raise ValueError("empty frame")
    r = sum(v * (i // SIZE) for i, v in enumerate(frame)) / total
    c = sum(v * (i % SIZE) for i, v in enumerate(frame)) / total
    return [r, c]


def motion(prev, nxt):
    """centroid(nxt) - centroid(prev)."""
    return sub(centroid(nxt), centroid(prev))


def infer_actions(frames, codebook):
    """The nearest code to the motion of each consecutive pair of frames."""
    return [nearest(motion(a, b), codebook) for a, b in zip(frames, frames[1:])]


def purity(latent_ids, true_actions):
    """Fraction of transitions whose true action is the most common one for
    their latent code. Exact Fraction; Fraction(1) for no transitions.
    """
    if not latent_ids:
        return Fraction(1)
    by_code = {}
    for code, action in zip(latent_ids, true_actions, strict=True):
        row = by_code.setdefault(code, {})
        row[action] = row.get(action, 0) + 1
    return Fraction(sum(max(row.values()) for row in by_code.values()), len(latent_ids))
