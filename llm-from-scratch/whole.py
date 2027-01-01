"""
The whole way, as one chain: the web, cleaned; a model pretrained on it; fine-tuned and
reinforced on sums; and one scorecard. Every function here is made of earlier stages.

DESIGN DECISION — which parts go in?
  Every variant of every part: too many runs to read.
  CHOSEN: the winner of each comparison. The refined web (stage 70), plain attention (the lowest
  loss at stage 86), SFT then GRPO (GRPO needs a model that already gets some right).

DESIGN DECISION — what stops the model from forgetting?
  Nothing: SFT on the sums alone, and the loss on stories goes from 0.6 to 17.
  CHOSEN: replay. Pieces of the pretraining text go into the fine-tuning data, as pairs whose
  answer is the text itself. It keeps most of the language, and costs some sums.
"""

import copy
from random import Random

import web
from judge import study
from refine import refine
from reinforce import grpo, reward
from tokenizer import decode, encode
from train import evaluate, train
from engine import init_params
from tune import accuracy, sft


def web_ids(merges, test, share=0.45):
    """The refined web of web.pages(), as token ids. test: the lines to keep out."""
    # TODO: stage 111: The web, as tokens
    raise NotImplementedError("web_ids")


def pretrain(ids, cfg, steps, seed=0):
    """New weights init_params(cfg, seed), trained `steps` steps on ids."""
    # TODO: stage 112: A new model
    raise NotImplementedError("pretrain")


def replay(ids, count, length, seed=0):
    """`count` pieces of the pretraining text as (prompt, answer) pairs: one token, then `length`."""
    # TODO: stage 113: Do not forget
    raise NotImplementedError("replay")


def post_train(params, cfg, sums, merges, stop, sft_steps, rl_steps, old=()):
    """A copy of params: SFT on sums + old (pairs to replay), then GRPO on the sums, scored by reward()."""
    # TODO: stage 114: Tune, then reinforce
    raise NotImplementedError("post_train")


def scorecard(params, cfg, val, sums, stop):
    """{"loss": loss on val ids, "sums": share of sums right}."""
    # TODO: stage 115: Two numbers
    raise NotImplementedError("scorecard")


def end_to_end(cfg, merges, val_text, sums, stop, steps=(600, 800, 800), keep=300):
    """web_ids (val_text kept out), pretrain, post_train with `keep` replayed pieces of 40 tokens.

    Returns the scorecards of the pretrained model and of the tuned one.
    """
    # TODO: stage 116: The whole way
    raise NotImplementedError("end_to_end")
