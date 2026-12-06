"""A VAE's arithmetic: sample a latent, price it, and scale it for diffusion.

DESIGN DECISION — why compress first?
A video model that denoises pixels pays for every pixel of every frame. Latent
diffusion (Rombach et al. 2021) trains a VAE once, then runs diffusion on its
latents, which are 8x smaller per side. This module is the bookkeeping that
makes that work: the reparameterization that lets a sample carry a gradient,
the KL that keeps latents near a standard normal, and the scale factor that
makes them unit-variance before the diffusion model sees them.
"""

import math


def reparameterize(mu, logvar, eps):
    """z = mu + sigma * eps, where sigma = exp(logvar / 2).

    The encoder outputs the log of the variance, not sigma: halve it before
    exponentiating.
    """
    return [m + math.exp(0.5 * lv) * e for m, lv, e in zip(mu, logvar, eps, strict=True)]


def kl_standard_normal(mu, logvar):
    """KL(N(mu, exp(logvar)) || N(0, 1)), summed over dimensions."""
    return 0.5 * sum(m * m + math.exp(lv) - 1.0 - lv for m, lv in zip(mu, logvar, strict=True))


def elbo_loss(x, x_hat, mu, logvar, beta=1.0):
    """Summed squared reconstruction error plus beta times the KL."""
    rec = sum((a - b) ** 2 for a, b in zip(x, x_hat, strict=True))
    return rec + beta * kl_standard_normal(mu, logvar)


def scale_factor(latents):
    """1 / std of every value in a batch of latent vectors (population std).

    Raise ValueError when every value is the same: there is no scale to fix.
    """
    values = [v for z in latents for v in z]
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / len(values)
    if var == 0:
        raise ValueError("latents have zero variance")
    return 1.0 / math.sqrt(var)
