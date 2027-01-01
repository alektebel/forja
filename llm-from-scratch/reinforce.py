"""
Reinforcement learning with a reward that a program checks (RLVR), by GRPO.

GRPO (Shao et al., 2024, DeepSeekMath) is PPO without the value model: for each prompt,
sample a group of answers, and use the group's own mean as the baseline. An answer is good
if it did better than its siblings.

DESIGN DECISION — what is the reward?
  A reward model, trained on preferences: it can be fooled, and it drifts.
  CHOSEN: a program runs the sum and compares. It cannot be argued with; it can still be
  gamed if it checks too little (reward hacking), so it checks the exact answer text.
"""

from random import Random

import numpy as np

from engine import clamp, exp, minimum
from generate import next_logits
from model import forward
from sampling import sample
from train import new_state
from tune import apply, batch_of, token_logprobs


def reward(prompt, answer):
    """1.0 if the answer text is exactly the sum in the prompt, then a full stop. Else 0.0."""
    # TODO: stage 103: A reward no one can argue with
    raise NotImplementedError("reward")


def advantages(rewards):
    """(r - mean) / std of the group. If all rewards are equal, all advantages are 0."""
    # TODO: stage 104: Better than its siblings
    raise NotImplementedError("advantages")


def sample_answer(params, cfg, prompt, stop, rng, temperature=1.0, most=4):
    """Answer ids drawn with sample(), up to `stop` or `most` tokens."""
    # TODO: stage 105: Try something
    raise NotImplementedError("sample_answer")


def clipped(logp, old, advantage, eps=0.2):
    """PPO's objective per token: min(ratio * A, clamp(ratio, 1 - eps, 1 + eps) * A)."""
    # TODO: stage 106: Not too far in one step
    raise NotImplementedError("clipped")


def kl(logp, ref):
    """DeepSeekMath's estimate of KL(pi || pi_ref) per token: e^(ref - logp) - (ref - logp) - 1."""
    # TODO: stage 107: Stay near the start
    raise NotImplementedError("kl")


def grpo_loss(logp, old, ref, advantage, mask, beta=0.04):
    """-(mean over each answer's tokens of clipped - beta * kl), then the mean over answers."""
    # TODO: stage 108: The loss of GRPO
    raise NotImplementedError("grpo_loss")


def group_batch(params, ref, cfg, prompt, answers):
    """The batch of one group, and the log probs of the policy that sampled it and of ref, as arrays."""
    # TODO: stage 109: Freeze the old policy
    raise NotImplementedError("group_batch")


def grpo(params, ref, cfg, prompts, score, steps, stop, group=8, inner=2, lr=0.0001, seed=0):
    """Each step: one prompt, `group` sampled answers, their advantages, `inner` updates.

    score(prompt, answer) gives the reward. Returns the mean reward of each step's group.
    """
    # TODO: stage 110: Learn from trying
    raise NotImplementedError("grpo")
