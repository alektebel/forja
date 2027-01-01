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
    # TODO: stage 132: One block, many times
    raise NotImplementedError("passes")


def looped_loss(params, cfg, x, y, times):
    """The mean over passes of cross_entropy(scores(params, state), y)."""
    # TODO: stage 133: Every pass readable
    raise NotImplementedError("looped_loss")


def confidence(logits):
    """(..., V) array -> the probability of the best token, (...): 1 / sum of e^(l - max)."""
    # TODO: stage 134: How sure?
    raise NotImplementedError("confidence")


def exits(confidences, threshold):
    """(P, B, T) -> (B, T): the first pass whose confidence reaches threshold, else the last."""
    # TODO: stage 135: When to stop
    raise NotImplementedError("exits")


def early_loss(all_logits, y, threshold):
    """Cross-entropy when each token uses the logits of its exit pass. Arrays. Also the mean passes used."""
    # TODO: stage 136: Was stopping worth it?
    raise NotImplementedError("early_loss")
