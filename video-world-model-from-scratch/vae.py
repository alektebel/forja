"""A VAE's arithmetic: sample a latent, price it, and scale it for diffusion.

DESIGN DECISION — why compress first?
A video model that denoises pixels pays for every pixel of every frame. Latent
diffusion (Rombach et al. 2021) trains a VAE once, then runs diffusion on its
latents, which are 8x smaller per side. This module is the bookkeeping that
makes that work: the reparameterization that lets a sample carry a gradient,
the KL that keeps latents near a standard normal, and the scale factor that
makes them unit-variance before the diffusion model sees them.
"""


def reparameterize(mu, logvar, eps):
    """z = mu + sigma * eps, where sigma = exp(logvar / 2).

    The encoder outputs the log of the variance, not sigma: halve it before
    exponentiating.
    """
    raise NotImplementedError("stage 1")


def kl_standard_normal(mu, logvar):
    """KL(N(mu, exp(logvar)) || N(0, 1)), summed over dimensions."""
    raise NotImplementedError("stage 2")


def elbo_loss(x, x_hat, mu, logvar, beta=1.0):
    """Summed squared reconstruction error plus beta times the KL."""
    raise NotImplementedError("stage 3")


def scale_factor(latents):
    """1 / std of every value in a batch of latent vectors (population std).

    Raise ValueError when every value is the same: there is no scale to fix.
    """
    raise NotImplementedError("stage 4")
