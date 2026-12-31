"""
Heads: the same attention, with less to remember.

When a model writes, it keeps the keys and values of every token it has read: 2 * C numbers
in each layer. With long texts and many users, that cache fills the memory of the GPU before
the weights do. Each idea here keeps fewer numbers, or reads fewer of them.

    MHA   every head its own keys and values       (your model)
    GQA   a group of heads shares them              (Llama 3, Mistral, MiniCPM)
    MQA   all heads share one                       (Shazeer 2019)
    MLA   one small latent, from which all heads make their own   (DeepSeek V3, Mistral Large 4)
    DSA   all of it is kept, but each token reads only the best k  (DeepSeek V3.2)

DESIGN DECISION — numbers or Tensors?
  CHOSEN: Tensors where the model trains with it (GQA, MLA, window), NumPy where only the
  idea matters (the indexer of DSA, the tiles of FlashAttention).
"""

import math

import numpy as np

from engine import Tensor, causal_mask, fill, rope, softmax
from model import attend, block, embed, merge_heads, rmsnorm, split_heads


def weights(cfg, kind, groups=2, latent=8, turn=4, seed=0):
    """Provided, not an exercise: random weights for a model with this kind of attention.

    kind: "mha", "gqa" (`groups` key heads), "mqa", "mla" (a latent of `latent` numbers and a
    turned key of `turn`), "dsa" (mha with an indexer), or "window" (mha weights).
    """
    from engine import init_params
    params = init_params(cfg, seed)
    rng, size = np.random.default_rng(seed + 1), cfg.width // cfg.heads
    w = lambda rows, cols: Tensor(rng.normal(0.0, 0.08, (rows, cols)))
    for b in params["blocks"]:
        if kind in ("gqa", "mqa"):
            keep = (groups if kind == "gqa" else 1) * size
            b["key"], b["value"] = w(cfg.width, keep), w(cfg.width, keep)
        if kind == "mla":
            del b["key"], b["value"]
            b.update(compress=w(cfg.width, latent), latent_norm=Tensor(np.ones(latent)),
                     up_key=w(latent, cfg.width), up_value=w(latent, cfg.width),
                     key_turn=w(cfg.width, turn), query_turn=w(cfg.width, cfg.heads * turn))
        if kind == "dsa":
            b.update(index_query=w(cfg.width, 4 * 8), index_key=w(cfg.width, 8), index_weight=w(cfg.width, 4))
    return params


def repeat_heads(k, heads):
    """(B, G, T, S) -> (B, heads, T, S). Key head g serves the query heads of group g, in order."""
    # TODO: stage 72: Fewer keys than queries
    raise NotImplementedError("repeat_heads")


def grouped_attention(x, w, heads):
    """self_attention, but keys and values have only as many heads as w["key"] has room for."""
    # TODO: stage 73: One function for MHA, GQA and MQA
    raise NotImplementedError("grouped_attention")


def mean_pool(w, heads, groups):
    """MHA weights (arrays) -> GQA weights: each group's key and value are the mean of its heads."""
    # TODO: stage 74: From MHA to GQA
    raise NotImplementedError("mean_pool")


def latent(x, w):
    """What MLA keeps for each token: the latent (B, T, L), normalised, and the turned key (B, 1, T, R)."""
    # TODO: stage 75: Keep a summary
    raise NotImplementedError("latent")


def latent_attention(x, w, heads):
    """Each head makes its keys and values from the latent; one turned key is shared by all."""
    # TODO: stage 76: Heads from the summary
    raise NotImplementedError("latent_attention")


def absorb(q, up_key, heads):
    """Queries (B, H, T, S) -> (B, H, T, L): q @ k.T equals absorb(q) @ latent.T. Arrays."""
    # TODO: stage 77: Never make the keys
    raise NotImplementedError("absorb")


def index_scores(x, w):
    """DSA's indexer, on arrays: I[b, t, s] = sum over j of weight[b, t, j] * relu(q[b, t, j] . k[b, s])."""
    # TODO: stage 78: A cheap judge for each pair
    raise NotImplementedError("index_scores")


def keep_best(scores, k):
    """(B, T, T) -> mask, True where a query may NOT look: the future, and all but its best k."""
    # TODO: stage 79: Choose k
    raise NotImplementedError("keep_best")


def sparse_attention(x, w, heads, k):
    """self_attention, where each token looks only at the k tokens its indexer likes best."""
    # TODO: stage 80: Read only the best
    raise NotImplementedError("sparse_attention")


def window_mask(queries, keys, width):
    """True where a query may NOT look: the future, and keys `width` or more tokens back."""
    # TODO: stage 81: Only the last few
    raise NotImplementedError("window_mask")


def window_attention(x, w, heads, width):
    """self_attention, but each token sees only itself and the width - 1 tokens before it."""
    # TODO: stage 82: A short memory
    raise NotImplementedError("window_attention")


def tile(q, k, v, first_q, first_k):
    """One tile of FlashAttention, on arrays: (m, l, o) for these queries and keys.

    m: the best score of each query, l: sum of exp(score - m), o: sum of exp(score - m) * v.
    first_q and first_k are the positions of q[0] and k[0], for the causal mask.
    """
    # TODO: stage 83: Attention in tiles
    raise NotImplementedError("tile")


def merge(a, b):
    """Two (m, l, o) of the same queries, over different keys -> one (m, l, o) over all of them."""
    # TODO: stage 84: Two tiles become one
    raise NotImplementedError("merge")


def tiled(q, k, v, size):
    """Causal attention of one head (T, S), never with more than size x size scores at once."""
    # TODO: stage 85: The whole loop
    raise NotImplementedError("tiled")


def forward_with(params, cfg, ids, attention):
    """model.forward, with attention(y, w, cfg.heads) in each block in place of self_attention."""
    # TODO: stage 86: Try them all
    raise NotImplementedError("forward_with")


if __name__ == "__main__":
    from engine import Config
    cfg = Config(vocab=320)
    for kind in ("mha", "gqa", "mqa", "mla"):
        params = weights(cfg, kind)
        print(kind, sum(t.data.size for b in params["blocks"] for t in b.values()), "weights in the blocks")
