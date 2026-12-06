"""Flow matching: learn a velocity, then integrate it from noise to data.

DESIGN DECISION — the convention.
t = 0 is pure noise and t = 1 is data. A training point is the straight line
x_t = (1 - t) * noise + t * data, and the target the network learns is that
line's velocity, data - noise. Rectified flow (Liu et al. 2022) and Flow
Matching (Lipman et al. 2022) are this objective; Wan and SD3 train with it.
Papers disagree about which end is t = 0 — check before copying a formula.
"""

import math


def interpolate(noise, data, t):
    """The point at time t on the straight line from noise (t=0) to data (t=1)."""
    return [(1.0 - t) * n + t * d for n, d in zip(noise, data, strict=True)]


def velocity_target(noise, data):
    """The velocity of that line: data - noise, the same at every t."""
    return [d - n for n, d in zip(noise, data, strict=True)]


def fm_loss(pred, noise, data):
    """Mean squared error between a predicted velocity and the target."""
    target = velocity_target(noise, data)
    return sum((p - v) ** 2 for p, v in zip(pred, target, strict=True)) / len(pred)


def timesteps(n, shift=1.0):
    """n Euler steps from t=0 to t=1: a list of n + 1 times.

    With shift = 1 the times are evenly spaced. Otherwise each noise level
    sigma = 1 - i/n becomes shift*sigma / (1 + (shift-1)*sigma) and t = 1 - that.
    A shift above 1 spends more steps near the noise end, where a
    high-resolution video still has its layout undecided.
    """
    if n < 1:
        raise ValueError("need at least one step")
    out = []
    for i in range(n + 1):
        sigma = 1.0 - i / n
        shifted = shift * sigma / (1.0 + (shift - 1.0) * sigma)
        out.append(1.0 - shifted)
    return out


def euler_sample(velocity_fn, noise, ts):
    """Integrate x' = velocity_fn(x, t) along ts, starting from noise."""
    x = list(noise)
    for a, b in zip(ts, ts[1:]):
        v = velocity_fn(x, a)
        x = [xi + (b - a) * vi for xi, vi in zip(x, v, strict=True)]
    return x


def one_step_error(velocity_fn, noise, n):
    """Euclidean distance between a one-step sample and an n-step sample.

    Zero means the flow is straight and one step is enough: what reflow buys.
    """
    many = euler_sample(velocity_fn, noise, timesteps(n))
    one = euler_sample(velocity_fn, noise, [0.0, 1.0])
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(many, one, strict=True)))
