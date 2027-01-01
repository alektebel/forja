"""
Scaling: for a fixed amount of compute, how big a model, and how much text?

Chinchilla (Hoffmann et al. 2022) trained hundreds of models and found that the best split of
a budget C = 6 N D (N weights, D tokens) grows both about as sqrt(C): about 20 tokens per weight.
Their "approach 2" is what you build here, small: for each budget, train several sizes, each
on the tokens the budget leaves it; the best size sits at the bottom of a parabola in log N.
Then fit a line through the best sizes in log-log.

DESIGN DECISION — count the embedding table?
  Kaplan et al. (2020) left it out, Chinchilla counted it.
  CHOSEN: the blocks only. At this size the table is most of the weights and would hide the
  rest; with 320 tokens it also does little work per weight.
"""

import math

import numpy as np

from engine import Config, init_params
from train import evaluate, train


def size(params):
    """The number of weights in the blocks, not the embedding table nor the last norm."""
    return sum(t.data.size for b in params["blocks"] for t in b.values())


def flops(n, tokens):
    """Training compute: 6 multiply-adds per weight per token (2 forward, 4 backward)."""
    return 6 * n * tokens


def tokens_for(budget, n):
    """The tokens a budget pays for with n weights."""
    return budget / (6 * n)


def steps_for(tokens, size=8, context=48):
    """Steps of `size` windows of `context` tokens to see that many tokens: at least 1."""
    return max(1, round(tokens / (size * context)))


def trial(width, budget, ids, val, seed=0):
    """Provided, not an exercise: train a 2-block model of this width on what the budget pays.

    Returns (weights in the blocks, loss on val).
    """
    cfg = Config(vocab=320, width=width, heads=max(1, width // 8))
    params = init_params(cfg, seed)
    n = size(params)
    train(params, cfg, ids, steps_for(tokens_for(budget, n)), seed=seed)
    return n, evaluate(params, cfg, val, cfg.context)


def bottom(sizes, losses):
    """The size at the bottom of the parabola through (log size, loss)."""
    a, b, _ = np.polyfit(np.log(sizes), losses, 2)
    return math.exp(-b / (2 * a))


def power_law(xs, ys):
    """(k, p) with y = k * x^p: a line through (log x, log y)."""
    p, log_k = np.polyfit(np.log(xs), np.log(ys), 1)
    return math.exp(log_k), float(p)


def plan(budget, k, p):
    """For a budget: (weights, tokens, tokens per weight), with weights = k * budget^p."""
    n = k * budget ** p
    d = tokens_for(budget, n)
    return n, d, d / n
