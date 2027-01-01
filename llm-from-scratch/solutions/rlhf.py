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
    h = rmsnorm(hidden(model, cfg, ids), model["norm"]) @ model["head"]
    return h.reshape(*ids.shape)


def reward_of(model, cfg, pairs):
    """(B,) Tensor: head_scores at the last token of each prompt + answer, 0s after it."""
    rows = [prompt + answer for prompt, answer in pairs]
    width = max(len(row) for row in rows)
    ids = np.array([row + [0] * (width - len(row)) for row in rows])
    return head_scores(model, cfg, ids)[np.arange(len(rows)), np.array([len(row) - 1 for row in rows])]


def train_reward(model, cfg, triples, steps, lr=0.001, size=16, seed=0):
    """Each step: `size` (prompt, better, worse) by rng.choice, bradley_terry of their rewards, apply."""
    rng, state, losses = Random(seed), new_state(model), []
    for _ in range(steps):
        some = [rng.choice(triples) for _ in range(size)]
        good = reward_of(model, cfg, [(p, a) for p, a, _ in some])
        bad = reward_of(model, cfg, [(p, b) for p, _, b in some])
        losses.append(apply(model, state, bradley_terry(good, bad), lr))
    return losses


def token_rewards(score, old, ref, mask, beta=0.1):
    """(B, T) array: -beta * (old - ref) on each answer token, and score[i] added on the last
    answer token of row i. InstructGPT's KL penalty, paid token by token."""
    out = -beta * (old - ref) * mask
    last = mask.shape[1] - 1 - mask[:, ::-1].argmax(1)
    out[np.arange(len(score)), last] += score
    return out


def gae(rewards, values, gamma=1.0, lam=0.95):
    """(B, T) advantages. From the end: delta = r[t] + gamma * V[t + 1] - V[t] (V after the
    end is 0), and A[t] = delta + gamma * lam * A[t + 1]."""
    adv, running, T = np.zeros(rewards.shape), 0.0, rewards.shape[1]
    for t in reversed(range(T)):
        after = values[:, t + 1] if t + 1 < T else 0.0
        running = rewards[:, t] + gamma * after - values[:, t] + gamma * lam * running
        adv[:, t] = running
    return adv


def ppo_loss(logp, values, old, advantage, returns, mask, c=0.5):
    """c * (masked mean of (values - returns)^2) - (masked mean of clipped(logp, old, advantage))."""
    policy = (clipped(logp, old, advantage) * mask).sum() / mask.sum()
    value = ((values - returns) ** 2 * mask).sum() / mask.sum()
    return value * c - policy


def ppo(model, ref, rm, cfg, prompts, steps, stop, group=8, inner=2, lr=0.0001, beta=0.1, seed=0):
    """GRPO's loop with a critic: rewards from rm, values from model's head, GAE, ppo_loss.

    Returns the mean reward (from rm) of each step's group.
    """
    rng, state, means = Random(seed), new_state(model), []
    for _ in range(steps):
        prompt = rng.choice(prompts)
        answers = [sample_answer(model, cfg, prompt, stop, rng) for _ in range(group)]
        score = reward_of(rm, cfg, [(prompt, a) for a in answers]).data
        x, y, m, old, ref_lp = group_batch(model, ref, cfg, prompt, answers)
        values = head_scores(model, cfg, x).data * m
        adv = gae(token_rewards(score, old, ref_lp, m, beta), values)
        for _ in range(inner):
            logp = token_logprobs(forward(model, cfg, x), y)
            apply(model, state, ppo_loss(logp, head_scores(model, cfg, x), old, adv, adv + values, m), lr)
        means.append(float(score.mean()))
    return means
