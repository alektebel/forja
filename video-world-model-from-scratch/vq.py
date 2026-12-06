"""Discrete tokens: a codebook, its gradients, and next-token prediction.

DESIGN DECISION — the gradient goes around the argmin.
nearest() is not differentiable. VQ-VAE (van den Oord et al. 2017) copies the
decoder's gradient straight through to the encoder, pulls the chosen code
toward the encoder output, and adds a commitment term so the encoder does not
run away from its code. Genie and IRIS tokenize video this way and then model
the tokens autoregressively, as a language model does.
"""


def nearest(vec, codebook):
    """Index of the closest code by squared distance; ties go to the lowest index."""
    raise NotImplementedError("stage 36")


def quantize(vectors, codebook):
    """(indices, quantized vectors). Each quantized vector is a fresh copy."""
    raise NotImplementedError("stage 37")


def vq_gradients(z, q, grad_out, beta=0.25):
    """Gradients for one vector.

    encoder: grad_out copied straight through, plus the commitment term
             2 * beta * (z - q).
    code:    2 * (q - z), from the codebook loss ||sg(z) - q||^2.
    Return (encoder_grad, code_grad).
    """
    raise NotImplementedError("stage 38")


def bigram_counts(sequences):
    """{token: {next_token: count}} over every adjacent pair in every sequence."""
    raise NotImplementedError("stage 39")


def predict_next(counts, token):
    """The most frequent next token, ties to the smallest. None if unseen."""
    raise NotImplementedError("stage 40")
