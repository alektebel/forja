"""Which video token may look at which: spatial, temporal, block-causal.

DESIGN DECISION — masks are built from positions, never from list order.
Each token carries (t, row, col). A world model that generates frame by frame
needs block-causal attention: full attention inside the current frame and
every past frame, nothing from the future. One future key in the mask and
training looks great while generation, where the future does not exist yet,
falls apart. leaks() is the audit for that.
"""


def spatial_mask(positions):
    """mask[i][j] is True when tokens i and j are in the same frame."""
    raise NotImplementedError("stage 24")


def temporal_mask(positions):
    """mask[i][j] is True when tokens i and j are at the same (row, col)."""
    raise NotImplementedError("stage 25")


def block_causal_mask(positions):
    """mask[i][j] is True when key j's frame is not after query i's frame."""
    raise NotImplementedError("stage 26")


def leaks(mask, positions):
    """Every (i, j) where query i may attend to key j from a later frame."""
    raise NotImplementedError("stage 27")
