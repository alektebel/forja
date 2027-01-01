"""
Perplexity: the loss, said as a number of choices.

A loss of 0.58 means little to most people. e^0.58 = 1.8 says: on new text the model is as
unsure as if it picked among 1.8 equally likely tokens each time. A model that knows nothing
picks among all 320 (e^5.77); one that is always right, among 1.

DESIGN DECISION — e or 2?
  Information theory counts in bits, 2^(loss in bits), and some papers report bits per byte.
  CHOSEN: e, because the loss is a natural log (log_softmax). Both give the same perplexity;
  only the loss changes its unit. Perplexity per token still depends on the tokenizer, so two
  models with different vocabularies cannot be compared on it.
"""

import math

from train import evaluate


def perplexity(params, cfg, ids, length):
    """e to the power of evaluate()'s loss on windows of `length` tokens."""
    # TODO: stage 157: Perplexity
    raise NotImplementedError("perplexity")
