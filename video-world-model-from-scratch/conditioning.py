"""Steering a world model: actions in, anchor frames pinned.

DESIGN DECISION — add to the conditioning vector, then check it matters.
An action is embedded and added to the timestep embedding, so it reaches
every block through adaLN without changing any shape. Anchor frames are real
frames inserted at noise level 1.0 (clean, in this course's convention): the
model must reach them, which stops it wandering. And a model can learn to
ignore its controls; action_sensitivity() is how you find out.
"""


def condition(t_emb, action, table):
    """t_emb + table[action]. Raise KeyError for an unknown action."""
    raise NotImplementedError("stage 33")


def apply_anchors(sequence, levels, anchors):
    """Copy sequence and levels; put each anchors[i] frame at i with level 1.0.

    Raise IndexError for an anchor outside the sequence. Do not change the inputs.
    """
    raise NotImplementedError("stage 34")


def action_sensitivity(model, frame, actions, noop="N"):
    """For each action except noop: mse(model(frame, action), model(frame, noop))."""
    raise NotImplementedError("stage 35")
