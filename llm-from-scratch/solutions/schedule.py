"""
Learning-rate schedules: how big a step, at each step.

train() warms up for 20 steps and then keeps the same rate to the end. Most models lower it
towards the end: small steps at the end let the weights settle in the valley that big steps
found. GPT-3, Llama and Chinchilla use a cosine; MiniCPM and DeepSeek V3 a
warmup-stable-decay (WSD), flat for most of the run and down in a line at the end.

DESIGN DECISION — cosine or WSD?
  A cosine needs the length of the run before it starts: stop it halfway and the rate is
  still high. Chinchilla found that a cosine set for 2x too many steps costs real loss.
  WSD stays flat, so one run can be branched at any step into a short decay: one long run
  gives the loss for many lengths. Both are here; train_scheduled takes either.
"""

import math
from random import Random

from train import batch, new_state, train_step


def cosine(step, lr, steps, warm=20, floor=0.1):
    """Up in a line to lr over `warm` steps, then down half a cosine to floor * lr at `steps`."""
    if step <= warm:
        return lr * step / warm
    done = (step - warm) / (steps - warm)
    return lr * (floor + (1 - floor) * 0.5 * (1 + math.cos(math.pi * done)))


def wsd(step, lr, steps, warm=20, cool=0.2):
    """Up in a line over `warm` steps, flat at lr, then down in a line to 0 over the last cool * steps."""
    if step <= warm:
        return lr * step / warm
    return lr * min(1.0, (steps - step) / (cool * steps))


def train_scheduled(params, cfg, ids, steps, schedule, lr=0.01, size=8, seed=0):
    """train(), with the rate of step s (from 1) given by schedule(s, lr, steps). Returns losses."""
    rng, state, losses = Random(seed), new_state(params), []
    for step in range(1, steps + 1):
        starts = [rng.randrange(len(ids) - cfg.context) for _ in range(size)]
        x, y = batch(ids, starts, cfg.context)
        losses.append(train_step(params, cfg, state, x, y, schedule(step, lr, steps)))
    return losses
