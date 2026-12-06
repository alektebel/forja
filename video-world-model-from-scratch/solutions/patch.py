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
    h, w = len(frame), len(frame[0])
    if h % p or w % p:
        raise ValueError("patch size %d does not divide %dx%d" % (p, h, w))
    tokens = []
    for i in range(0, h, p):
        for j in range(0, w, p):
            tok = []
            for di in range(p):
                for dj in range(p):
                    tok.extend(frame[i + di][j + dj])
            tokens.append(tok)
    return tokens


def unpatchify(tokens, h, w, p):
    """The inverse of patchify. Raise ValueError if the token count is wrong."""
    if len(tokens) != (h // p) * (w // p):
        raise ValueError("expected %d tokens" % ((h // p) * (w // p)))
    c = len(tokens[0]) // (p * p)
    frame = [[None] * w for _ in range(h)]
    per_row = w // p
    for n, tok in enumerate(tokens):
        i, j = (n // per_row) * p, (n % per_row) * p
        for k in range(p * p):
            frame[i + k // p][j + k % p] = list(tok[k * c:(k + 1) * c])
    return frame


def video_tokens(frames, p):
    """Patchify each frame. Return (tokens, positions), position = (t, row, col).

    row and col count patches, not pixels.
    """
    tokens, positions = [], []
    for t, frame in enumerate(frames):
        per_row = len(frame[0]) // p
        for n, tok in enumerate(patchify(frame, p)):
            tokens.append(tok)
            positions.append((t, n // per_row, n % per_row))
    return tokens, positions
