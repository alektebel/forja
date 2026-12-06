"""Training a frame-by-frame model to survive its own mistakes.

DESIGN DECISION — the train/test gap is the whole problem.
Trained only on real past frames (teacher forcing), a model never sees its own
slightly-wrong output, then has to condition on nothing else at generation
time. Scheduled sampling (Bengio et al. 2015) sometimes feeds it its own
prediction. Diffusion forcing (Chen et al. 2024) gives every frame its own
noise level, so a noisy, uncertain past is a normal input. drift() measures
what both are fighting.
"""


def independent_levels(n, rng):
    """One noise level per frame: n draws of rng.random(), in order."""
    raise NotImplementedError("stage 28")


def noisy_sequence(frames, noises, levels):
    """interpolate(noise_i, frame_i, level_i) for every frame.

    Raise ValueError if the three lists differ in length.
    """
    raise NotImplementedError("stage 29")


def scheduled_inputs(real, predicted, p_model, rng):
    """Frame i is predicted[i] when rng.random() < p_model, else real[i].

    Draw exactly one random number per frame, in order.
    """
    raise NotImplementedError("stage 30")


def rollout(model, first, actions):
    """Generate autoregressively: frames[0] = first, then model(last, action)."""
    raise NotImplementedError("stage 31")


def drift(generated, real):
    """Mean squared error per step between generated and real frames."""
    raise NotImplementedError("stage 32")
