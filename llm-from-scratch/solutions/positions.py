"""
Positions: how does a model know where a token is?

Attention alone does not care about order: shuffle the keys and the mix is the same. Each way
of telling it the order is one function here, tried in the same model:

    none       no positions at all (NoPE): the causal mask is the only hint
    learned    a table of one vector per position, added to the tokens (GPT-2)
    sinusoid   a fixed table of waves, added to the tokens (Vaswani et al. 2017)
    rope       queries and keys turned by an angle per position (your stage 29; Llama)
    alibi      a penalty on each score, growing with the distance (Press et al. 2022)

DESIGN DECISION — what to measure?
  Loss at the length trained on, and at twice that length: a table of positions has no row
  for position 60, and that is where the ways differ most.
"""

import math

import numpy as np

from engine import Tensor, causal_mask, fill, rope, softmax
from model import block, embed, merge_heads, rmsnorm, split_heads
from train import batch, cross_entropy


def weights(cfg, seed=0):
    """Provided, not an exercise: init_params plus params["pos"], (cfg.context, C)."""
    from engine import init_params
    params = init_params(cfg, seed)
    params["pos"] = Tensor(np.random.default_rng(seed + 1).normal(0.0, 0.02, (cfg.context, cfg.width)))
    return params


def sinusoid(T, C):
    """(T, C) array: column 2i is sin(t / 10000^(2i / C)), column 2i + 1 the cos of the same."""
    angle = np.arange(T)[:, None] / 10000.0 ** (np.arange(0, C, 2) / C)
    table = np.zeros((T, C))
    table[:, 0::2], table[:, 1::2] = np.sin(angle), np.cos(angle)
    return table


def slopes(heads):
    """ALiBi's slopes: 2^(-8 (h + 1) / heads) for each head h."""
    return 2.0 ** (-8.0 * (np.arange(heads) + 1) / heads)


def alibi(heads, T):
    """(heads, T, T) array: -slope[h] * (i - j) for a query i and a key j before it, 0 after."""
    i, j = np.arange(T)[:, None], np.arange(T)
    return -slopes(heads)[:, None, None] * np.maximum(i - j, 0)


def attention_with(x, w, heads, turn, bias):
    """self_attention with turn() in place of rope, and bias added to the scores before the mask."""
    q, k, v = (split_heads(x @ w[name], heads) for name in ("query", "key", "value"))
    scores = turn(q) @ turn(k).swap() / math.sqrt(q.shape[-1]) + bias
    mask = causal_mask(q.shape[-2], k.shape[-2])
    return merge_heads(softmax(fill(scores, mask, float("-inf"))) @ v) @ w["out"]


def placed(params, x, kind):
    """x plus a table of positions, for "learned" and "sinusoid"; x as it is for the others."""
    T, C = x.shape[-2:]
    if kind == "learned":
        return x + params["pos"][:T]
    if kind == "sinusoid":
        return x + sinusoid(T, C)
    return x


def forward_as(params, cfg, ids, kind):
    """model.forward with positions of this kind: none, learned, sinusoid, rope or alibi."""
    T = ids.shape[1]
    x = placed(params, embed(params["embed"], ids), kind)
    turn = rope if kind == "rope" else (lambda t: t)
    bias = alibi(cfg.heads, T) if kind == "alibi" else 0.0
    for w in params["blocks"]:
        x = block(x, w, lambda y, w=w: attention_with(y, w, cfg.heads, turn, bias))
    return rmsnorm(x, params["norm"]) @ params["embed"].swap()


def loss_at(params, cfg, ids, kind, length):
    """evaluate(), with forward_as and windows of `length` tokens."""
    x, y = batch(ids, range(0, len(ids) - length, length), length)
    return float(cross_entropy(forward_as(params, cfg, x, kind), y).data)
