"""Discrete tokens: a codebook, its gradients, and next-token prediction.

DESIGN DECISION — the gradient goes around the argmin.
nearest() is not differentiable. VQ-VAE (van den Oord et al. 2017) copies the
decoder's gradient straight through to the encoder, pulls the chosen code
toward the encoder output, and adds a commitment term so the encoder does not
run away from its code. Genie and IRIS tokenize video this way and then model
the tokens autoregressively, as a language model does.
"""

from tensor import sqdist


def nearest(vec, codebook):
    """Index of the closest code by squared distance; ties go to the lowest index."""
    best, best_d = None, None
    for i, code in enumerate(codebook):
        d = sqdist(vec, code)
        if best_d is None or d < best_d:
            best, best_d = i, d
    return best


def quantize(vectors, codebook):
    """(indices, quantized vectors). Each quantized vector is a fresh copy."""
    ids = [nearest(v, codebook) for v in vectors]
    return ids, [list(codebook[i]) for i in ids]


def vq_gradients(z, q, grad_out, beta=0.25):
    """Gradients for one vector.

    encoder: grad_out copied straight through, plus the commitment term
             2 * beta * (z - q).
    code:    2 * (q - z), from the codebook loss ||sg(z) - q||^2.
    Return (encoder_grad, code_grad).
    """
    enc = [g + 2.0 * beta * (a - b) for g, a, b in zip(grad_out, z, q, strict=True)]
    code = [2.0 * (b - a) for a, b in zip(z, q, strict=True)]
    return enc, code


def bigram_counts(sequences):
    """{token: {next_token: count}} over every adjacent pair in every sequence."""
    counts = {}
    for seq in sequences:
        for a, b in zip(seq, seq[1:]):
            row = counts.setdefault(a, {})
            row[b] = row.get(b, 0) + 1
    return counts


def predict_next(counts, token):
    """The most frequent next token, ties to the smallest. None if unseen."""
    row = counts.get(token)
    if not row:
        return None
    return min(row, key=lambda b: (-row[b], b))
