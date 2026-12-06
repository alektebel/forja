"""Flow matching: learn a velocity, then integrate it from noise to data.

DESIGN DECISION — the convention.
t = 0 is pure noise and t = 1 is data. A training point is the straight line
x_t = (1 - t) * noise + t * data, and the target the network learns is that
line's velocity, data - noise. Rectified flow (Liu et al. 2022) and Flow
Matching (Lipman et al. 2022) are this objective; Wan and SD3 train with it.
Papers disagree about which end is t = 0 — check before copying a formula.
"""


def interpolate(noise, data, t):
    """The point at time t on the straight line from noise (t=0) to data (t=1)."""
    raise NotImplementedError("stage 5")


def velocity_target(noise, data):
    """The velocity of that line: data - noise, the same at every t."""
    raise NotImplementedError("stage 6")


def fm_loss(pred, noise, data):
    """Mean squared error between a predicted velocity and the target."""
    raise NotImplementedError("stage 7")


def timesteps(n, shift=1.0):
    """n Euler steps from t=0 to t=1: a list of n + 1 times.

    With shift = 1 the times are evenly spaced. Otherwise each noise level
    sigma = 1 - i/n becomes shift*sigma / (1 + (shift-1)*sigma) and t = 1 - that.
    A shift above 1 spends more steps near the noise end, where a
    high-resolution video still has its layout undecided.
    """
    raise NotImplementedError("stage 8")


def euler_sample(velocity_fn, noise, ts):
    """Integrate x' = velocity_fn(x, t) along ts, starting from noise."""
    raise NotImplementedError("stage 9")


def one_step_error(velocity_fn, noise, n):
    """Euclidean distance between a one-step sample and an n-step sample.

    Zero means the flow is straight and one step is enough: what reflow buys.
    """
    raise NotImplementedError("stage 10")
