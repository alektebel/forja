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
    x, y, m = batch_of(pairs)
    return (token_logprobs(forward(params, cfg, x), y) * m).sum(1)


def bradley_terry(good, bad):
    """Mean of -log sigmoid(good - bad): small when the good ones score higher."""
    return -log_sigmoid(good - bad).mean()


def dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta):
    """Bradley-Terry on DPO's rewards: beta * (log pi - log pi_ref) of each answer."""
    return bradley_terry((chosen - ref_chosen) * beta, (rejected - ref_rejected) * beta)


def wrong_pairs(params, cfg, pairs, stop):
    """(prompt, right answer, the model's own answer) for every pair the model gets wrong."""
    found = []
    for prompt, answer in pairs:
        said = reply(params, cfg, prompt, stop)
        if said != answer:
            found.append((prompt, answer, said))
    return found


def with_nll(loss, chosen, tokens, alpha):
    """loss + alpha * the mean -log p per token of the chosen answers: keeps them likely (RPO)."""
    return loss + chosen.sum() * (-alpha / tokens)


def dpo(params, ref, cfg, triples, steps, lr=0.001, beta=0.1, alpha=0.0, size=16, seed=0):
    """`steps` updates of dpo_loss (with_nll if alpha) on `size` triples drawn with Random(seed)."""
    rng, state, losses = Random(seed), new_state(params), []
    for _ in range(steps):
        some = [rng.choice(triples) for _ in range(size)]
        good, bad = [(p, a) for p, a, _ in some], [(p, s) for p, _, s in some]
        chosen = seq_logprob(params, cfg, good)
        loss = dpo_loss(chosen, seq_logprob(params, cfg, bad), seq_logprob(ref, cfg, good).data,
                        seq_logprob(ref, cfg, bad).data, beta)
        loss = with_nll(loss, chosen, sum(len(a) for _, a in good), alpha)
        losses.append(apply(params, state, loss, lr))
    return losses
