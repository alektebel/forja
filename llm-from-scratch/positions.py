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
    # TODO: stage 137: Waves for positions
    raise NotImplementedError("sinusoid")


def slopes(heads):
    """ALiBi's slopes: 2^(-8 (h + 1) / heads) for each head h."""
    # TODO: stage 138: One slope per head
    raise NotImplementedError("slopes")


def alibi(heads, T):
    """(heads, T, T) array: -slope[h] * (i - j) for a query i and a key j before it, 0 after."""
    # TODO: stage 139: The penalty
    raise NotImplementedError("alibi")


def attention_with(x, w, heads, turn, bias):
    """self_attention with turn() in place of rope, and bias added to the scores before the mask."""
    # TODO: stage 140: One attention for all
    raise NotImplementedError("attention_with")


def placed(params, x, kind):
    """x plus a table of positions, for "learned" and "sinusoid"; x as it is for the others."""
    # TODO: stage 141: Tables are added
    raise NotImplementedError("placed")


def forward_as(params, cfg, ids, kind):
    """model.forward with positions of this kind: none, learned, sinusoid, rope or alibi."""
    # TODO: stage 142: One model, five ways
    raise NotImplementedError("forward_as")


def loss_at(params, cfg, ids, kind, length):
    """evaluate(), with forward_as and windows of `length` tokens."""
    # TODO: stage 143: Longer than trained
    raise NotImplementedError("loss_at")
