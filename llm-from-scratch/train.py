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
    # TODO: stage 34: Questions and answers
    raise NotImplementedError("batch")


def cross_entropy(logits, targets):
    """Mean of -log(probability given to the right token), as a Tensor."""
    # TODO: stage 35: Measure surprise
    raise NotImplementedError("cross_entropy")


def warmup(step, lr, steps):
    """The learning rate at `step` (from 1): climbs in a line to `lr`, then stays."""
    # TODO: stage 36: Start slowly
    raise NotImplementedError("warmup")


def clip(grads, limit):
    """Scale all arrays by one factor so their joint length is at most `limit`.

    Returns new arrays.
    """
    # TODO: stage 37: No giant steps
    raise NotImplementedError("clip")


def adam(grad, m, v, t, b1=0.9, b2=0.99, eps=1e-8):
    """One Adam update at step `t` (from 1). Returns (direction, new m, new v).

    m averages the gradient, v averages its square. Both start at 0, so divide by
    1 - b ** t before using them.
    """
    # TODO: stage 38: A step size for each weight
    raise NotImplementedError("adam")


def decay(weight, lr, rate):
    """Shrink a matrix by lr * rate of itself. Vectors come back unchanged."""
    # TODO: stage 39: Keep weights small
    raise NotImplementedError("decay")


def new_state(params):
    """Provided, not an exercise: the step count and Adam's averages, all zero."""
    m, v = ({name: np.zeros(t.shape) for name, t in leaves(params)} for _ in range(2))
    return {"t": 0, "m": m, "v": v}


def gradients(params, cfg, x, y):
    """The loss as a float, and one gradient array per weight, in leaves() order.

    Calling it twice gives the same answer twice. Changes no weight.
    """
    # TODO: stage 40: Which way is better?
    raise NotImplementedError("gradients")


def train_step(params, cfg, state, x, y, lr):
    """One update of every weight. Returns the loss before it.

    Clip at 1.0; decay at rate 0.01; state["t"] counts the steps.
    """
    # TODO: stage 41: Learn once
    raise NotImplementedError("train_step")


def evaluate(params, cfg, ids, length):
    """Loss on text the model did not train on: windows side by side, none shared.

    Use every full window that fits. Changes nothing.
    """
    # TODO: stage 42: Test on new text
    raise NotImplementedError("evaluate")


def train(params, cfg, ids, steps, lr=0.01, size=8, seed=0):
    """Run `steps` updates on random windows of cfg.context tokens. Returns losses.

    Each step draws `size` starts with Random(seed); warm up over 20 steps.
    """
    # TODO: stage 43: Train your GPT
    raise NotImplementedError("train")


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
