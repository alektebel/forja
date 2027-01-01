"""
Experts: a feedforward that only uses part of itself for each token.

A mixture of experts (MoE) keeps E feedforwards in each block and a router that sends each
token to its best k. The model has E times the weights, and each token still pays for k.
DeepSeek V3, Mistral Large, MiniMax, GLM and MiMo are all built this way.

DESIGN DECISION — dispatch, or every expert on every token?
  Real MoE sends each token only to its experts: that is the whole saving.
  CHOSEN: here every expert runs on every token and the gates of the others are 0. Same
  numbers, simpler code, no saving in time. The saving is counted, not had.
"""

from random import Random

import numpy as np

from engine import Tensor, fill, silu, softmax
from model import embed, rmsnorm, self_attention
from train import batch, warmup, new_state
from tune import apply


def weights(cfg, experts, seed=0):
    """Provided, not an exercise: init_params with `experts` feedforwards and a router per block.

    up, gate: (E, C, 2C); down: (E, 2C, C); router: (C, E). One expert = one dense feedforward.
    """
    from engine import init_params
    params = init_params(cfg, seed)
    rng, C = np.random.default_rng(seed + 1), cfg.width
    w = lambda *shape: Tensor(rng.normal(0.0, 0.08, shape))
    for b in params["blocks"]:
        b.update(up=w(experts, C, 2 * C), gate=w(experts, C, 2 * C), down=w(experts, 2 * C, C),
                 router=w(C, experts))
    return params


def train_on(params, cfg, ids, steps, loss_of, lr=0.01, size=8, seed=0):
    """train(), for any loss: loss_of(params, x, y) -> a loss Tensor. Returns the losses."""
    # TODO: stage 117: Train on any loss
    raise NotImplementedError("train_on")


def top_k(scores, k):
    """(B, T, E) array -> bool (B, T, E), True at each token's k best experts."""
    # TODO: stage 118: Pick the experts
    raise NotImplementedError("top_k")


def gates(logits, chosen):
    """Softmax over the chosen experts only; 0 for the others. logits: Tensor (B, T, E)."""
    # TODO: stage 119: How much of each
    raise NotImplementedError("gates")


def expert(x, w, e):
    """Expert e: model.feedforward with up[e], gate[e] and down[e]."""
    # TODO: stage 120: One expert
    raise NotImplementedError("expert")


def mixture(x, w, g):
    """The sum over experts of expert(x, w, e) times its gate g[..., e:e + 1]."""
    # TODO: stage 121: Mix them
    raise NotImplementedError("mixture")


def load(chosen):
    """The share of the choices that went to each expert: (E,) summing to 1."""
    # TODO: stage 122: Who gets the work?
    raise NotImplementedError("load")


def balance_loss(logits, chosen):
    """Switch Transformer: E * sum over e of load[e] * (mean router probability of e)."""
    # TODO: stage 123: Pay for imbalance
    raise NotImplementedError("balance_loss")


def route(x, w, k, bias):
    """(router logits, chosen). Chosen by logits + bias: the bias moves the choice, not the gates."""
    # TODO: stage 124: A bias that only chooses
    raise NotImplementedError("route")


def nudge(bias, share, rate):
    """DeepSeek V3: raise the bias of experts below the mean share, lower those above."""
    # TODO: stage 125: Move the bias
    raise NotImplementedError("nudge")


def moe_forward(params, cfg, ids, k, biases, seen):
    """model.forward with mixture() in place of feedforward. Appends (logits, chosen) to seen."""
    # TODO: stage 126: A model of experts
    raise NotImplementedError("moe_forward")
