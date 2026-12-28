"""
Training: show the model text, measure its surprise, nudge every weight.

DESIGN DECISION — plain gradient steps or Adam?
  Embedding rows of rare tokens get tiny gradients and would barely move.
  CHOSEN: Adam, which rescales each weight by its own recent gradient size.

DESIGN DECISION — where does weight decay go?
  Added to the gradient, Adam's rescaling distorts it.
  CHOSEN: applied to the weight directly (AdamW), and never to norm gains.
"""

import math
from random import Random

import numpy as np

from engine import leaves, log_softmax
from model import forward


def batch(ids, starts, length):
    """Two (len(starts), length) int arrays: windows of `ids`, and what comes next."""
    x = np.array([ids[s:s + length] for s in starts])
    y = np.array([ids[s + 1:s + length + 1] for s in starts])
    return x, y


def cross_entropy(logits, targets):
    """Mean of -log(probability given to the right token), as a Tensor."""
    B, T = targets.shape
    logp = log_softmax(logits)
    return -logp[np.arange(B)[:, None], np.arange(T), targets].mean()


def warmup(step, lr, steps):
    """The learning rate at `step` (from 1): climbs in a line to `lr`, then stays."""
    return lr * min(1.0, step / steps)


def clip(grads, limit):
    """Scale all arrays by one factor so their joint length is at most `limit`.

    Returns new arrays.
    """
    length = math.sqrt(sum(float((g * g).sum()) for g in grads))
    if length <= limit:
        return grads
    return [g * (limit / length) for g in grads]


def adam(grad, m, v, t, b1=0.9, b2=0.99, eps=1e-8):
    """One Adam update at step `t` (from 1). Returns (direction, new m, new v).

    m averages the gradient, v averages its square. Both start at 0, so divide by
    1 - b ** t before using them.
    """
    m = b1 * m + (1 - b1) * grad
    v = b2 * v + (1 - b2) * grad * grad
    direction = (m / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + eps)
    return direction, m, v


def decay(weight, lr, rate):
    """Shrink a matrix by lr * rate of itself. Vectors come back unchanged."""
    if weight.ndim < 2:
        return weight
    return weight * (1 - lr * rate)


def new_state(params):
    """Provided, not an exercise: the step count and Adam's averages, all zero."""
    m, v = ({name: np.zeros(t.shape) for name, t in leaves(params)} for _ in range(2))
    return {"t": 0, "m": m, "v": v}


def gradients(params, cfg, x, y):
    """The loss as a float, and one gradient array per weight, in leaves() order.

    Calling it twice gives the same answer twice. Changes no weight.
    """
    named = leaves(params)
    for _, t in named:
        t.grad = None
    loss = cross_entropy(forward(params, cfg, x), y)
    loss.backward()
    return float(loss.data), [t.grad for _, t in named]


def train_step(params, cfg, state, x, y, lr):
    """One update of every weight. Returns the loss before it.

    Clip at 1.0; decay at rate 0.01; state["t"] counts the steps.
    """
    loss, grads = gradients(params, cfg, x, y)
    state["t"] += 1
    for (name, t), grad in zip(leaves(params), clip(grads, 1.0)):
        direction, state["m"][name], state["v"][name] = adam(
            grad, state["m"][name], state["v"][name], state["t"])
        t.data = decay(t.data, lr, 0.01) - lr * direction
    return loss


def evaluate(params, cfg, ids, length):
    """Loss on text the model did not train on: windows side by side, none shared.

    Use every full window that fits. Changes nothing.
    """
    starts = range(0, len(ids) - length, length)
    x, y = batch(ids, starts, length)
    return float(cross_entropy(forward(params, cfg, x), y).data)


def train(params, cfg, ids, steps, lr=0.01, size=8, seed=0):
    """Run `steps` updates on random windows of cfg.context tokens. Returns losses.

    Each step draws `size` starts with Random(seed); warm up over 20 steps.
    """
    rng, state, losses = Random(seed), new_state(params), []
    for step in range(1, steps + 1):
        starts = [rng.randrange(len(ids) - cfg.context) for _ in range(size)]
        x, y = batch(ids, starts, cfg.context)
        losses.append(train_step(params, cfg, state, x, y, warmup(step, lr, 20)))
    return losses


if __name__ == "__main__":
    import time
    import corpus
    from engine import Config, init_params
    from tokenizer import encode, train_bpe
    merges = train_bpe(corpus.TRAIN_TEXT, 64)
    ids, val = encode(corpus.TRAIN_TEXT, merges), encode(corpus.VAL_TEXT, merges)
    cfg = Config(vocab=320)
    params = init_params(cfg)
    print("before:", round(evaluate(params, cfg, val, cfg.context), 3))
    begin = time.time()
    train(params, cfg, ids, 600)
    print("after 600 steps:", round(evaluate(params, cfg, val, cfg.context), 3),
          f"({time.time() - begin:.1f}s)")
