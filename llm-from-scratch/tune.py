"""
Supervised fine-tuning: show the model the answers, and grade it only on the answers.

A model that read stories continues any text as a story. To make it answer, train it on
(prompt, answer) pairs, with a loss on the answer tokens only: the prompt is given, not
something to learn to write.

DESIGN DECISION — what does the loss count?
  Every token, as in pretraining: the model also learns to write prompts.
  CHOSEN: only the answer (the mask is 1 on it). This is what InstructGPT and most chat
  models do for the user's turns.
"""

from random import Random

import numpy as np

from engine import leaves, log_softmax
from generate import next_logits
from model import forward
from train import adam, clip, decay, new_state


def join(prompt, answer):
    """Prompt and answer ids as one list, and a mask: 0 on the prompt, 1 on the answer."""
    # TODO: stage 87: Prompt and answer
    raise NotImplementedError("join")


def shift(ids, mask):
    """Inputs, the token that follows each of them, and the mask of that following token."""
    # TODO: stage 88: What comes next
    raise NotImplementedError("shift")


def pad(rows):
    """[(inputs, targets, mask)] -> three int arrays (B, T), with 0 after the end of short rows."""
    # TODO: stage 89: Rows of one length
    raise NotImplementedError("pad")


def token_logprobs(logits, targets):
    """(B, T) Tensor: the log probability the model gave to each target token."""
    # TODO: stage 90: How sure of each target?
    raise NotImplementedError("token_logprobs")


def masked_loss(logits, targets, mask):
    """Mean of -log p over the tokens where the mask is 1."""
    # TODO: stage 91: Grade the answer only
    raise NotImplementedError("masked_loss")


def apply(params, state, loss, lr):
    """backward(), then the step of train_step: clip at 1, Adam, decay 0.01. Empties the gradients."""
    # TODO: stage 92: One step, for any loss
    raise NotImplementedError("apply")


def batch_of(pairs):
    """[(prompt ids, answer ids)] -> (inputs, targets, mask), ready for forward."""
    # TODO: stage 93: Pairs to a batch
    raise NotImplementedError("batch_of")


def sft(params, cfg, pairs, steps, lr=0.01, size=16, seed=0):
    """`steps` updates, each on `size` pairs drawn with Random(seed). Returns the losses."""
    # TODO: stage 94: Fine-tuning
    raise NotImplementedError("sft")


def reply(params, cfg, prompt, stop, most=4):
    """Greedy answer ids: the best next token, again and again, up to `stop` or `most` tokens."""
    # TODO: stage 95: Answer, then stop
    raise NotImplementedError("reply")


def accuracy(params, cfg, pairs, stop):
    """The share of (prompt, answer) pairs where reply gives exactly the answer."""
    # TODO: stage 96: How many are right?
    raise NotImplementedError("accuracy")
