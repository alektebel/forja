"""
Learning from preferences: of two answers, this one is better.

A reward model learns a score r with P(a better than b) = sigmoid(r_a - r_b): Bradley-Terry.
DPO (Rafailov et al., 2023) showed that the policy itself can be that score:
r = beta * (log pi(y) - log pi_ref(y)). So there is no reward model and no RL loop, only a loss.

DESIGN DECISION — where do the pairs come from?
  People ranking answers: what InstructGPT did, and what costs most.
  CHOSEN: the model's own wrong answers (rejected) against the right ones (chosen). A program
  knows which is right here. DPO never samples while it trains: it only reads these pairs.
"""

from random import Random

from engine import log_sigmoid
from model import forward
from train import new_state
from tune import apply, batch_of, reply, token_logprobs


def seq_logprob(params, cfg, pairs):
    """(B,) Tensor: log p of each whole answer given its prompt, the sum over its answer tokens."""
    # TODO: stage 97: How likely is a whole answer?
    raise NotImplementedError("seq_logprob")


def bradley_terry(good, bad):
    """Mean of -log sigmoid(good - bad): small when the good ones score higher."""
    # TODO: stage 98: Which is better?
    raise NotImplementedError("bradley_terry")


def dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta):
    """Bradley-Terry on DPO's rewards: beta * (log pi - log pi_ref) of each answer."""
    # TODO: stage 99: The model is the reward
    raise NotImplementedError("dpo_loss")


def wrong_pairs(params, cfg, pairs, stop):
    """(prompt, right answer, the model's own answer) for every pair the model gets wrong."""
    # TODO: stage 100: Pairs from its mistakes
    raise NotImplementedError("wrong_pairs")


def with_nll(loss, chosen, tokens, alpha):
    """loss + alpha * the mean -log p per token of the chosen answers: keeps them likely (RPO)."""
    # TODO: stage 101: Keep the good answer likely
    raise NotImplementedError("with_nll")


def dpo(params, ref, cfg, triples, steps, lr=0.001, beta=0.1, alpha=0.0, size=16, seed=0):
    """`steps` updates of dpo_loss (with_nll if alpha) on `size` triples drawn with Random(seed)."""
    # TODO: stage 102: Preference tuning
    raise NotImplementedError("dpo")
