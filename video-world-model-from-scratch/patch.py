"""Patchify: turn a latent frame, then a latent video, into tokens.

DESIGN DECISION — tokens and positions travel together.
A transformer sees a set of vectors; the order in a Python list means nothing
to attention. video_tokens() returns each token's (t, row, col) next to it, so
RoPE and the attention masks can use the position instead of the list index.
"""


def patchify(frame, p):
    """Cut an H x W x C frame (nested lists) into p x p patches.

    Patches come in row-major order. Each token lists its pixels row by row,
    and each pixel's channels in order. Raise ValueError if p does not divide
    H and W.
    """
    raise NotImplementedError("stage 11")


def unpatchify(tokens, h, w, p):
    """The inverse of patchify. Raise ValueError if the token count is wrong."""
    raise NotImplementedError("stage 12")


def video_tokens(frames, p):
    """Patchify each frame. Return (tokens, positions), position = (t, row, col).

    row and col count patches, not pixels.
    """
    raise NotImplementedError("stage 13")
