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
    rng, state, losses = Random(seed), new_state(params), []
    for step in range(1, steps + 1):
        starts = [rng.randrange(len(ids) - cfg.context) for _ in range(size)]
        x, y = batch(ids, starts, cfg.context)
        losses.append(apply(params, state, loss_of(params, x, y), warmup(step, lr, 20)))
    return losses


def top_k(scores, k):
    """(B, T, E) array -> bool (B, T, E), True at each token's k best experts."""
    best = np.argsort(-scores, axis=-1, kind="stable")[..., :k]
    chosen = np.zeros(scores.shape, dtype=bool)
    np.put_along_axis(chosen, best, True, axis=-1)
    return chosen


def gates(logits, chosen):
    """Softmax over the chosen experts only; 0 for the others. logits: Tensor (B, T, E)."""
    return softmax(fill(logits, ~chosen, float("-inf")))


def expert(x, w, e):
    """Expert e: model.feedforward with up[e], gate[e] and down[e]."""
    return (x @ w["up"][e]) * silu(x @ w["gate"][e]) @ w["down"][e]


def mixture(x, w, g):
    """The sum over experts of expert(x, w, e) times its gate g[..., e:e + 1]."""
    out = expert(x, w, 0) * g[..., 0:1]
    for e in range(1, g.shape[-1]):
        out = out + expert(x, w, e) * g[..., e:e + 1]
    return out


def load(chosen):
    """The share of the choices that went to each expert: (E,) summing to 1."""
    counts = chosen.reshape(-1, chosen.shape[-1]).sum(0)
    return counts / counts.sum()


def balance_loss(logits, chosen):
    """Switch Transformer: E * sum over e of load[e] * (mean router probability of e)."""
    probs = softmax(logits).reshape(-1, logits.shape[-1]).mean(0)
    return (probs * load(chosen)).sum() * logits.shape[-1]


def route(x, w, k, bias):
    """(router logits, chosen). Chosen by logits + bias: the bias moves the choice, not the gates."""
    logits = x @ w["router"]
    return logits, top_k(logits.data + bias, k)


def nudge(bias, share, rate):
    """DeepSeek V3: raise the bias of experts below the mean share, lower those above."""
    return bias + rate * np.sign(1.0 / len(share) - share)


def moe_forward(params, cfg, ids, k, biases, seen):
    """model.forward with mixture() in place of feedforward. Appends (logits, chosen) to seen."""
    x = embed(params["embed"], ids)
    for w, bias in zip(params["blocks"], biases):
        x = x + self_attention(rmsnorm(x, w["norm1"]), w, cfg.heads)
        h = rmsnorm(x, w["norm2"])
        logits, chosen = route(h, w, k, bias)
        seen.append((logits, chosen))
        x = x + mixture(h, w, gates(logits, chosen))
    return rmsnorm(x, params["norm"]) @ params["embed"].swap()
