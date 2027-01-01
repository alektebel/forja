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
    return prompt + answer, [0] * len(prompt) + [1] * len(answer)


def shift(ids, mask):
    """Inputs, the token that follows each of them, and the mask of that following token."""
    return ids[:-1], ids[1:], mask[1:]


def pad(rows):
    """[(inputs, targets, mask)] -> three int arrays (B, T), with 0 after the end of short rows."""
    width = max(len(row[0]) for row in rows)
    grid = lambda k: np.array([row[k] + [0] * (width - len(row[k])) for row in rows])
    return grid(0), grid(1), grid(2)


def token_logprobs(logits, targets):
    """(B, T) Tensor: the log probability the model gave to each target token."""
    B, T = targets.shape
    return log_softmax(logits)[np.arange(B)[:, None], np.arange(T), targets]


def masked_loss(logits, targets, mask):
    """Mean of -log p over the tokens where the mask is 1."""
    return -(token_logprobs(logits, targets) * mask).sum() / mask.sum()


def apply(params, state, loss, lr):
    """backward(), then the step of train_step: clip at 1, Adam, decay 0.01. Empties the gradients."""
    loss.backward()
    named = leaves(params)
    grads = clip([np.zeros(t.shape) if t.grad is None else t.grad for _, t in named], 1.0)
    state["t"] += 1
    for (name, t), grad in zip(named, grads):
        direction, state["m"][name], state["v"][name] = adam(grad, state["m"][name], state["v"][name], state["t"])
        t.data, t.grad = decay(t.data, lr, 0.01) - lr * direction, None
    return float(loss.data)


def batch_of(pairs):
    """[(prompt ids, answer ids)] -> (inputs, targets, mask), ready for forward."""
    return pad([shift(*join(prompt, answer)) for prompt, answer in pairs])


def sft(params, cfg, pairs, steps, lr=0.01, size=16, seed=0):
    """`steps` updates, each on `size` pairs drawn with Random(seed). Returns the losses."""
    rng, state, losses = Random(seed), new_state(params), []
    for _ in range(steps):
        x, y, m = batch_of([rng.choice(pairs) for _ in range(size)])
        losses.append(apply(params, state, masked_loss(forward(params, cfg, x), y, m), lr))
    return losses


def reply(params, cfg, prompt, stop, most=4):
    """Greedy answer ids: the best next token, again and again, up to `stop` or `most` tokens."""
    ids = []
    while len(ids) < most and (not ids or ids[-1] != stop):
        scores = next_logits(params, cfg, prompt + ids)
        ids.append(scores.index(max(scores)))
    return ids


def accuracy(params, cfg, pairs, stop):
    """The share of (prompt, answer) pairs where reply gives exactly the answer."""
    return sum(reply(params, cfg, p, stop) == a for p, a in pairs) / len(pairs)
