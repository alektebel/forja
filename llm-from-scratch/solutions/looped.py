"""
Looped: the same block, again and again.

A looped transformer reuses one block's weights T times (Dehghani et al. 2019, Universal
Transformers; Geiping et al. 2025). It thinks longer without more weights. If every pass can
be read out, an easy token can stop early and a hard one keep going.

DESIGN DECISION — read out every pass, or only the last?
  Only the last: the early passes learn nothing that can be read.
  CHOSEN: the loss is the mean over all passes, so each one must be readable.
"""

import numpy as np

from engine import Tensor, log_softmax
from model import block, embed, self_attention
from ahead import scores
from train import cross_entropy


def passes(params, cfg, ids, times):
    """embed, then params["blocks"][0] `times` times. The hidden state after each: a list."""
    x, w, states = embed(params["embed"], ids), params["blocks"][0], []
    for _ in range(times):
        x = block(x, w, lambda y: self_attention(y, w, cfg.heads))
        states.append(x)
    return states


def looped_loss(params, cfg, x, y, times):
    """The mean over passes of cross_entropy(scores(params, state), y)."""
    losses = [cross_entropy(scores(params, s), y) for s in passes(params, cfg, x, times)]
    return sum(losses[1:], losses[0]) * (1.0 / times)


def confidence(logits):
    """(..., V) array -> the probability of the best token, (...): 1 / sum of e^(l - max)."""
    return 1.0 / np.exp(logits - logits.max(-1, keepdims=True)).sum(-1)


def exits(confidences, threshold):
    """(P, B, T) -> (B, T): the first pass whose confidence reaches threshold, else the last."""
    sure = confidences >= threshold
    sure[-1] = True
    return sure.argmax(0)


def early_loss(all_logits, y, threshold):
    """Cross-entropy when each token uses the logits of its exit pass. Arrays. Also the mean passes used."""
    where = exits(confidence(all_logits), threshold)
    chosen = np.take_along_axis(all_logits, where[None, ..., None], 0)[0]
    logp = np.take_along_axis(log_softmax(Tensor(chosen)).data, y[..., None], -1)[..., 0]
    return float(-logp.mean()), float(where.mean() + 1)
