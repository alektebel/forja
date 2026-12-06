"""Latent actions: recover the controls from video that has no labels.

DESIGN DECISION — judge the codes afterwards, not during.
Genie (Bruce et al. 2024) learns a small discrete action code from pairs of
frames, with no controller data. Here the "encoder" is the sprite's motion and
the codebook is given; the lesson is the audit. A latent code only has a name
once you compare it with real actions, and a blocked move (walking into a
wall) looks exactly like doing nothing.
"""



def centroid(frame):
    """Mass-weighted (row, col) of a flattened SIZE x SIZE frame.

    Raise ValueError for a frame with no mass.
    """
    raise NotImplementedError("stage 41")


def motion(prev, nxt):
    """centroid(nxt) - centroid(prev)."""
    raise NotImplementedError("stage 42")


def infer_actions(frames, codebook):
    """The nearest code to the motion of each consecutive pair of frames."""
    raise NotImplementedError("stage 43")


def purity(latent_ids, true_actions):
    """Fraction of transitions whose true action is the most common one for
    their latent code. Exact Fraction; Fraction(1) for no transitions.
    """
    raise NotImplementedError("stage 44")
