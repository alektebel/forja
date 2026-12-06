"""Steering a world model: actions in, anchor frames pinned.

DESIGN DECISION — add to the conditioning vector, then check it matters.
An action is embedded and added to the timestep embedding, so it reaches
every block through adaLN without changing any shape. Anchor frames are real
frames inserted at noise level 1.0 (clean, in this course's convention): the
model must reach them, which stops it wandering. And a model can learn to
ignore its controls; action_sensitivity() is how you find out.
"""

from tensor import add, mse


def condition(t_emb, action, table):
    """t_emb + table[action]. Raise KeyError for an unknown action."""
    if action not in table:
        raise KeyError(action)
    return add(t_emb, table[action])


def apply_anchors(sequence, levels, anchors):
    """Copy sequence and levels; put each anchors[i] frame at i with level 1.0.

    Raise IndexError for an anchor outside the sequence. Do not change the inputs.
    """
    seq, lv = [list(f) for f in sequence], list(levels)
    for i, frame in anchors.items():
        if not 0 <= i < len(seq):
            raise IndexError(i)
        seq[i], lv[i] = list(frame), 1.0
    return seq, lv


def action_sensitivity(model, frame, actions, noop="N"):
    """For each action except noop: mse(model(frame, action), model(frame, noop))."""
    base = model(frame, noop)
    return {a: mse(model(frame, a), base) for a in actions if a != noop}
