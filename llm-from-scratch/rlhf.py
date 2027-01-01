"""
RLHF as InstructGPT did it: a reward model, a critic, and PPO.

Stage 103's GRPO needed a program to say if an answer is right. For "be helpful" there is no
such program. InstructGPT (Ouyang et al., 2022) learns one: people pick the better of two
answers, a reward model learns to score them with Bradley-Terry (stage 98), and PPO
(Schulman et al., 2017) trains the policy against it. PPO also learns a value for each
token, the reward it expects from there: the critic. Advantages come from rewards and values
by GAE (Schulman et al., 2016). GRPO's whole point was to drop that critic.

Here the sums have an exact checker, so a learned reward is only there to show the mechanism.
It is trained on pairs that the checker labels, and it can still be wrong where the checker
is not: that is what "reward hacking" feeds on.

DESIGN DECISION — a separate critic, or a head on the policy?
  InstructGPT: a separate value model, as big as the policy, started from the reward model.
  CHOSEN: one more output on the policy itself (TRL's "value head"): one model, one apply(),
  half the memory. The value loss then also moves the policy's weights; its weight c keeps
  that small.
DESIGN DECISION — how many answers per step?
  CHOSEN: GRPO's layout, `group` answers to one prompt, so that the only difference from
  GRPO is the baseline: a critic's guess per token, or the mean of the group.
"""

import copy
from random import Random

import numpy as np

from ahead import hidden
from engine import Tensor
from model import forward, rmsnorm
from prefer import bradley_terry
from reinforce import clipped, group_batch, sample_answer
from train import new_state
from tune import apply, token_logprobs


def with_head(params, seed=0):
    """Provided, not an exercise: a copy of params with params["head"], a (C, 1) matrix."""
    model = copy.deepcopy(params)
    model["head"] = Tensor(np.random.default_rng(seed).normal(0.0, 0.08, (params["embed"].shape[1], 1)))
    return model


def head_scores(model, cfg, ids):
    """(B, T) Tensor: one number per position, rmsnorm(hidden, model["norm"]) @ model["head"]."""
    # TODO: stage 170: One number per position
    raise NotImplementedError("head_scores")


def reward_of(model, cfg, pairs):
    """(B,) Tensor: head_scores at the last token of each prompt + answer, 0s after it."""
    # TODO: stage 171: A reward for an answer
    raise NotImplementedError("reward_of")


def train_reward(model, cfg, triples, steps, lr=0.001, size=16, seed=0):
    """Each step: `size` (prompt, better, worse) by rng.choice, bradley_terry of their rewards, apply."""
    # TODO: stage 172: Learn what is better
    raise NotImplementedError("train_reward")


def token_rewards(score, old, ref, mask, beta=0.1):
    """(B, T) array: -beta * (old - ref) on each answer token, and score[i] added on the last
    answer token of row i. InstructGPT's KL penalty, paid token by token."""
    # TODO: stage 173: A reward per token
    raise NotImplementedError("token_rewards")


def gae(rewards, values, gamma=1.0, lam=0.95):
    """(B, T) advantages. From the end: delta = r[t] + gamma * V[t + 1] - V[t] (V after the
    end is 0), and A[t] = delta + gamma * lam * A[t + 1]."""
    # TODO: stage 174: Advantages from a critic
    raise NotImplementedError("gae")


def ppo_loss(logp, values, old, advantage, returns, mask, c=0.5):
    """c * (masked mean of (values - returns)^2) - (masked mean of clipped(logp, old, advantage))."""
    # TODO: stage 175: PPO's loss
    raise NotImplementedError("ppo_loss")


def ppo(model, ref, rm, cfg, prompts, steps, stop, group=8, inner=2, lr=0.0001, beta=0.1, seed=0):
    """GRPO's loop with a critic: rewards from rm, values from model's head, GAE, ppo_loss.

    Returns the mean reward (from rm) of each step's group.
    """
    # TODO: stage 176: PPO with a reward model
    raise NotImplementedError("ppo")
