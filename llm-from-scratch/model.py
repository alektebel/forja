"""
The transformer: the pieces you built, on arrays, stacked into a model.

Shapes: B sequences in a batch, T tokens each, C numbers per token, H heads.
`w` is one block's weights: w["query"], w["key"], ... (see engine.init_params).

DESIGN DECISION — normalise before or after each step?
  CHOSEN: before (pre-norm). The residual path from input to output stays untouched,
  so gradients reach the first layer.

DESIGN DECISION — a separate matrix for the output scores?
  CHOSEN: reuse the embedding table. A token's score is how well the final vector
  matches that token's own embedding.
"""

import math

from engine import causal_mask, fill, rope, silu, softmax


def embed(table, ids):
    """Swap each id for its row of `table`: (B, T) ints -> (B, T, C)."""
    # TODO: stage 25: A vector for each token
    raise NotImplementedError("embed")


def rmsnorm(x, gain, eps=1e-6):
    """Divide each token's vector by its root mean square, then multiply by `gain`.

    `eps` is added to the mean of squares, inside the root.
    """
    # TODO: stage 26: Keep numbers in range
    raise NotImplementedError("rmsnorm")


def split_heads(x, heads):
    """(B, T, C) -> (B, H, T, C / H): head 0 gets the first C / H numbers."""
    # TODO: stage 27: Several looks at once
    raise NotImplementedError("split_heads")


def merge_heads(x):
    """(B, H, T, S) -> (B, T, H * S): undo split_heads."""
    # TODO: stage 28: Put the heads together
    raise NotImplementedError("merge_heads")


def attend(q, k, v):
    """Your stage 22 on arrays: scores, causal mask, softmax, mix.

    There may be fewer queries than keys: then the queries are the newest tokens.
    """
    # TODO: stage 29: Attention on arrays
    raise NotImplementedError("attend")


def self_attention(x, w, heads):
    """Project x to queries, keys and values; attend in every head; project out."""
    # TODO: stage 30: A sentence reads itself
    raise NotImplementedError("self_attention")


def feedforward(x, w):
    """SwiGLU: (x @ up) times silu(x @ gate), then @ down."""
    # TODO: stage 31: Time to think
    raise NotImplementedError("feedforward")


def block(x, w, attention):
    """x plus attention, then plus feedforward; each reads a normalised copy.

    `attention` is a function of one argument, the normalised x.
    """
    # TODO: stage 32: One layer
    raise NotImplementedError("block")


def forward(params, cfg, ids):
    """Token ids (B, T) -> scores for the next token (B, T, vocab)."""
    # TODO: stage 33: The whole model
    raise NotImplementedError("forward")


if __name__ == "__main__":
    import numpy as np
    from engine import Config, init_params, leaves
    cfg = Config(vocab=320)
    params = init_params(cfg)
    print("parameters:", sum(t.data.size for _, t in leaves(params)))
    print("scores:", forward(params, cfg, np.arange(6).reshape(2, 3)).shape)
