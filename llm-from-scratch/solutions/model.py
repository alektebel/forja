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
    return table[ids]


def rmsnorm(x, gain, eps=1e-6):
    """Divide each token's vector by its root mean square, then multiply by `gain`.

    `eps` is added to the mean of squares, inside the root.
    """
    return x / ((x * x).mean(-1, keepdims=True) + eps) ** 0.5 * gain


def split_heads(x, heads):
    """(B, T, C) -> (B, H, T, C / H): head 0 gets the first C / H numbers."""
    B, T, C = x.shape
    return x.reshape(B, T, heads, C // heads).transpose(0, 2, 1, 3)


def merge_heads(x):
    """(B, H, T, S) -> (B, T, H * S): undo split_heads."""
    B, H, T, S = x.shape
    return x.transpose(0, 2, 1, 3).reshape(B, T, H * S)


def attend(q, k, v):
    """Your stage 22 on arrays: scores, causal mask, softmax, mix.

    There may be fewer queries than keys: then the queries are the newest tokens.
    """
    scores = q @ k.swap() / math.sqrt(q.shape[-1])
    mask = causal_mask(q.shape[-2], k.shape[-2])
    return softmax(fill(scores, mask, float("-inf"))) @ v


def self_attention(x, w, heads):
    """Project x to queries, keys and values; attend in every head; project out."""
    q, k, v = (split_heads(x @ w[name], heads) for name in ("query", "key", "value"))
    return merge_heads(attend(rope(q), rope(k), v)) @ w["out"]


def feedforward(x, w):
    """SwiGLU: (x @ up) times silu(x @ gate), then @ down."""
    return (x @ w["up"]) * silu(x @ w["gate"]) @ w["down"]


def block(x, w, attention):
    """x plus attention, then plus feedforward; each reads a normalised copy.

    `attention` is a function of one argument, the normalised x.
    """
    x = x + attention(rmsnorm(x, w["norm1"]))
    return x + feedforward(rmsnorm(x, w["norm2"]), w)


def forward(params, cfg, ids):
    """Token ids (B, T) -> scores for the next token (B, T, vocab)."""
    x = embed(params["embed"], ids)
    for w in params["blocks"]:
        x = block(x, w, lambda y: self_attention(y, w, cfg.heads))
    return rmsnorm(x, params["norm"]) @ params["embed"].swap()


if __name__ == "__main__":
    import numpy as np
    from engine import Config, init_params, leaves
    cfg = Config(vocab=320)
    params = init_params(cfg)
    print("parameters:", sum(t.data.size for _, t in leaves(params)))
    print("scores:", forward(params, cfg, np.arange(6).reshape(2, 3)).shape)
