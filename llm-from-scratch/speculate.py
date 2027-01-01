"""
Speculative decoding: a small model guesses, the big one checks many guesses at once.

Writing is one token per call of the big model, and each call waits for the last. A small
draft model writes k tokens cheaply; the big model reads them all in ONE forward, which
gives its own choice after every prefix. Keep the draft's tokens as long as they agree, then
take the big model's token where they first differ (or after the last one): every call
gives at least one token, and up to k + 1. (Leviathan et al., 2023; Chen et al., 2023.)

With greedy choices the text is exactly the big model's own, whatever the draft says. A bad
draft only costs time. The paper's version for sampling accepts a guess with probability
min(1, p_big / p_draft) and keeps the big model's distribution exactly; it is not here.

DESIGN DECISION — what does it save?
  Calls of the big model, one after another: on a GPU each call costs about the same for 1
  or 5 tokens, because reading the weights is the cost. Arithmetic it does not save: the
  rejected guesses are wasted work. Here there is no cache, so the check rereads the text.
  CHOSEN: count the calls, and say so.
"""

import numpy as np

from generate import next_logits
from model import forward
from sampling import greedy


def draft(params, cfg, ids, k):
    """k tokens from the draft model, each its greedy choice after the text so far."""
    # TODO: stage 177: A small model guesses
    raise NotImplementedError("draft")


def verify(params, cfg, ids, proposed):
    """ONE forward on ids + proposed: the greedy choice after each of the last len(proposed) + 1
    prefixes, as a list of ints."""
    # TODO: stage 178: Check all guesses at once
    raise NotImplementedError("verify")


def accept(proposed, checked):
    """The guesses up to the first one that differs from checked, then checked's token there."""
    # TODO: stage 179: Keep what agrees
    raise NotImplementedError("accept")


def speculative(big, cfg, small, small_cfg, ids, n, k):
    """n new tokens, k guesses at a time. Returns (ids + the new tokens, calls of the big model).

    ValueError if ids, n new tokens and k guesses do not fit in cfg.context.
    """
    # TODO: stage 180: Speculative decoding
    raise NotImplementedError("speculative")
