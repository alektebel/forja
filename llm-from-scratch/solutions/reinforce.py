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
    a, b = prompt.rstrip("=").split("+")
    return 1.0 if answer == f"{int(a) + int(b)}." else 0.0


def advantages(rewards):
    """(r - mean) / std of the group. If all rewards are equal, all advantages are 0."""
    mean = sum(rewards) / len(rewards)
    std = (sum((r - mean) ** 2 for r in rewards) / len(rewards)) ** 0.5
    return [0.0 if std == 0 else (r - mean) / std for r in rewards]


def sample_answer(params, cfg, prompt, stop, rng, temperature=1.0, most=4):
    """Answer ids drawn with sample(), up to `stop` or `most` tokens."""
    ids = []
    while len(ids) < most and (not ids or ids[-1] != stop):
        ids.append(sample(next_logits(params, cfg, prompt + ids), rng, temperature))
    return ids


def clipped(logp, old, advantage, eps=0.2):
    """PPO's objective per token: min(ratio * A, clamp(ratio, 1 - eps, 1 + eps) * A)."""
    ratio = exp(logp - old)
    return minimum(ratio * advantage, clamp(ratio, 1 - eps, 1 + eps) * advantage)


def kl(logp, ref):
    """DeepSeekMath's estimate of KL(pi || pi_ref) per token: e^(ref - logp) - (ref - logp) - 1."""
    gap = ref - logp
    return exp(gap) - gap - 1.0


def grpo_loss(logp, old, ref, advantage, mask, beta=0.04):
    """-(mean over each answer's tokens of clipped - beta * kl), then the mean over answers."""
    gain = (clipped(logp, old, advantage) - kl(logp, ref) * beta) * mask
    return -(gain.sum(1) / mask.sum(1)).mean()


def group_batch(params, ref, cfg, prompt, answers):
    """The batch of one group, and the log probs of the policy that sampled it and of ref, as arrays."""
    x, y, m = batch_of([(prompt, a) for a in answers])
    old = token_logprobs(forward(params, cfg, x), y).data
    return x, y, m, old, token_logprobs(forward(ref, cfg, x), y).data


def grpo(params, ref, cfg, prompts, score, steps, stop, group=8, inner=2, lr=0.0001, seed=0):
    """Each step: one prompt, `group` sampled answers, their advantages, `inner` updates.

    score(prompt, answer) gives the reward. Returns the mean reward of each step's group.
    """
    rng, state, means = Random(seed), new_state(params), []
    for _ in range(steps):
        prompt = rng.choice(prompts)
        answers = [sample_answer(params, cfg, prompt, stop, rng) for _ in range(group)]
        rewards = [score(prompt, a) for a in answers]
        x, y, m, old, ref_lp = group_batch(params, ref, cfg, prompt, answers)
        adv = np.array(advantages(rewards))[:, None]
        for _ in range(inner):
            apply(params, state, grpo_loss(token_logprobs(forward(params, cfg, x), y), old, ref_lp, adv, m), lr)
        means.append(sum(rewards) / group)
    return means
