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
    groups = k.shape[1]
    return k[:, np.arange(heads) // (heads // groups)]


def grouped_attention(x, w, heads):
    """self_attention, but keys and values have only as many heads as w["key"] has room for."""
    groups = w["key"].shape[1] // (x.shape[-1] // heads)
    q = split_heads(x @ w["query"], heads)
    k, v = (repeat_heads(split_heads(x @ w[name], groups), heads) for name in ("key", "value"))
    return merge_heads(attend(rope(q), rope(k), v)) @ w["out"]


def mean_pool(w, heads, groups):
    """MHA weights (arrays) -> GQA weights: each group's key and value are the mean of its heads."""
    rows, size = w["key"].shape[0], w["key"].shape[1] // heads
    pool = lambda a: a.reshape(rows, groups, heads // groups, size).mean(2).reshape(rows, groups * size)
    return {**w, "key": pool(w["key"]), "value": pool(w["value"])}


def latent(x, w):
    """What MLA keeps for each token: the latent (B, T, L), normalised, and the turned key (B, 1, T, R)."""
    B, T, _ = x.shape
    c = rmsnorm(x @ w["compress"], w["latent_norm"])
    return c, rope((x @ w["key_turn"]).reshape(B, 1, T, -1))


def latent_attention(x, w, heads):
    """Each head makes its keys and values from the latent; one turned key is shared by all."""
    c, turned = latent(x, w)
    q, q_turned = split_heads(x @ w["query"], heads), rope(split_heads(x @ w["query_turn"], heads))
    k, v = split_heads(c @ w["up_key"], heads), split_heads(c @ w["up_value"], heads)
    scores = (q @ k.swap() + q_turned @ turned.swap()) / math.sqrt(q.shape[-1] + q_turned.shape[-1])
    mask = causal_mask(q.shape[-2], k.shape[-2])
    return merge_heads(softmax(fill(scores, mask, float("-inf"))) @ v) @ w["out"]


def absorb(q, up_key, heads):
    """Queries (B, H, T, S) -> (B, H, T, L): q @ k.T equals absorb(q) @ latent.T. Arrays."""
    rows = up_key.shape[0]
    return q @ up_key.reshape(rows, heads, -1).transpose(1, 2, 0)


def index_scores(x, w):
    """DSA's indexer, on arrays: I[b, t, s] = sum over j of weight[b, t, j] * relu(q[b, t, j] . k[b, s])."""
    B, T, _ = x.shape
    k = x @ w["index_key"]
    q = (x @ w["index_query"]).reshape(B, T, -1, k.shape[-1])
    dots = np.maximum(0.0, np.einsum("btjd,bsd->btjs", q, k))
    return np.einsum("btj,btjs->bts", x @ w["index_weight"], dots)


def keep_best(scores, k):
    """(B, T, T) -> mask, True where a query may NOT look: the future, and all but its best k."""
    T = scores.shape[-1]
    future = causal_mask(T, T)
    order = np.argsort(-np.where(future, -np.inf, scores), axis=-1, kind="stable")[..., :k]
    hide = np.ones(scores.shape, dtype=bool)
    np.put_along_axis(hide, order, False, axis=-1)
    return hide | future


def sparse_attention(x, w, heads, k):
    """self_attention, where each token looks only at the k tokens its indexer likes best."""
    hide = keep_best(index_scores(x.data, {name: t.data for name, t in w.items()}), k)
    q, kk, v = (split_heads(x @ w[name], heads) for name in ("query", "key", "value"))
    scores = rope(q) @ rope(kk).swap() / math.sqrt(q.shape[-1])
    return merge_heads(softmax(fill(scores, hide[:, None], float("-inf"))) @ v) @ w["out"]


def window_mask(queries, keys, width):
    """True where a query may NOT look: the future, and keys `width` or more tokens back."""
    i = np.arange(keys - queries, keys)[:, None]
    j = np.arange(keys)
    return (j > i) | (j <= i - width)


def window_attention(x, w, heads, width):
    """self_attention, but each token sees only itself and the width - 1 tokens before it."""
    q, k, v = (split_heads(x @ w[name], heads) for name in ("query", "key", "value"))
    scores = rope(q) @ rope(k).swap() / math.sqrt(q.shape[-1])
    mask = window_mask(q.shape[-2], k.shape[-2], width)
    return merge_heads(softmax(fill(scores, mask, float("-inf"))) @ v) @ w["out"]


def tile(q, k, v, first_q, first_k):
    """One tile of FlashAttention, on arrays: (m, l, o) for these queries and keys.

    m: the best score of each query, l: sum of exp(score - m), o: sum of exp(score - m) * v.
    first_q and first_k are the positions of q[0] and k[0], for the causal mask.
    """
    scores = q @ k.T / math.sqrt(q.shape[-1])
    late = np.arange(first_k, first_k + len(k)) > np.arange(first_q, first_q + len(q))[:, None]
    scores = np.where(late, -np.inf, scores)
    m = scores.max(-1, keepdims=True)
    p = np.exp(scores - m)
    return m, p.sum(-1, keepdims=True), p @ v


def merge(a, b):
    """Two (m, l, o) of the same queries, over different keys -> one (m, l, o) over all of them."""
    m = np.maximum(a[0], b[0])
    old, new = np.exp(a[0] - m), np.exp(b[0] - m)
    return m, old * a[1] + new * b[1], old * a[2] + new * b[2]


def tiled(q, k, v, size):
    """Causal attention of one head (T, S), never with more than size x size scores at once."""
    rows = []
    for i in range(0, len(q), size):
        state = tile(q[i:i + size], k[:size], v[:size], i, 0)
        for j in range(size, i + size, size):
            state = merge(state, tile(q[i:i + size], k[j:j + size], v[j:j + size], i, j))
        rows.append(state[2] / state[1])
    return np.concatenate(rows)


def forward_with(params, cfg, ids, attention):
    """model.forward, with attention(y, w, cfg.heads) in each block in place of self_attention."""
    x = embed(params["embed"], ids)
    for w in params["blocks"]:
        x = block(x, w, lambda y, w=w: attention(y, w, cfg.heads))
    return rmsnorm(x, params["norm"]) @ params["embed"].swap()


if __name__ == "__main__":
    from engine import Config
    cfg = Config(vocab=320)
    for kind in ("mha", "gqa", "mqa", "mla"):
        params = weights(cfg, kind)
        print(kind, sum(t.data.size for b in params["blocks"] for t in b.values()), "weights in the blocks")
