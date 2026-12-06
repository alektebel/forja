"""A Diffusion Transformer block, conditioned through adaLN-Zero.

DESIGN DECISION — condition by modulation, and start as the identity.
DiT (Peebles & Xie 2022) does not feed the timestep in as a token. It maps the
conditioning vector to a shift, a scale and a gate for each sub-layer and
applies them after a LayerNorm with no learned affine. The gate multiplies the
residual branch; initialised to zero, every block starts as the identity, and
a deep stack trains stably. Wan's blocks use the same design.
"""

import math

from tensor import add, dot, matvec, mul


def timestep_embedding(t, dim, max_period=10000.0):
    """Sinusoidal embedding: [cos(t*f_0..f_{h-1})] + [sin(t*f_0..f_{h-1})].

    h = dim // 2 and f_i = exp(-ln(max_period) * i / h).
    """
    half = dim // 2
    freqs = [math.exp(-math.log(max_period) * i / half) for i in range(half)]
    return [math.cos(t * f) for f in freqs] + [math.sin(t * f) for f in freqs]


def layer_norm(x, eps=1e-6):
    """(x - mean) / sqrt(var + eps), population variance, no learned affine."""
    mean = sum(x) / len(x)
    var = sum((v - mean) ** 2 for v in x) / len(x)
    return [(v - mean) / math.sqrt(var + eps) for v in x]


def modulate(x, shift, scale):
    """layer_norm(x) * (1 + scale) + shift.

    The 1 + matters: a zero scale must leave the normalized x unchanged.
    """
    return [n * (1.0 + sc) + sh for n, sh, sc in zip(layer_norm(x), shift, scale, strict=True)]


def adaln_params(cond, weight):
    """matvec(weight, cond) cut into six equal vectors:
    (shift1, scale1, gate1, shift2, scale2, gate2).

    Raise ValueError if the output length is not a multiple of six.
    """
    out = matvec(weight, cond)
    if len(out) % 6:
        raise ValueError("adaLN output must split into six")
    d = len(out) // 6
    return tuple(out[k * d:(k + 1) * d] for k in range(6))


def attention(q, k, v, mask=None):
    """Scaled dot-product attention over lists of token vectors.

    mask[i][j] is True when query i may attend to key j. Raise ValueError if a
    query may attend to nothing.
    """
    d = len(q[0])
    out = []
    for i, qi in enumerate(q):
        allowed = [j for j in range(len(k)) if mask is None or mask[i][j]]
        if not allowed:
            raise ValueError("query %d sees no key" % i)
        logits = [dot(qi, k[j]) / math.sqrt(d) for j in allowed]
        top = max(logits)
        weights = [math.exp(s - top) for s in logits]
        total = sum(weights)
        row = [0.0] * len(v[0])
        for w, j in zip(weights, allowed):
            row = [r + (w / total) * x for r, x in zip(row, v[j])]
        out.append(row)
    return out


def dit_block(tokens, cond, ada_weight, mlp_weight, mask=None):
    """One DiT block with adaLN-Zero:

        h = modulate(x, shift1, scale1);  x = x + gate1 * attention(h, h, h, mask)
        h = modulate(x, shift2, scale2);  x = x + gate2 * (mlp_weight @ h)
    """
    sh1, sc1, g1, sh2, sc2, g2 = adaln_params(cond, ada_weight)
    h = [modulate(x, sh1, sc1) for x in tokens]
    a = attention(h, h, h, mask)
    x = [add(t, mul(g1, ai)) for t, ai in zip(tokens, a)]
    h = [modulate(xi, sh2, sc2) for xi in x]
    return [add(xi, mul(g2, matvec(mlp_weight, hi))) for xi, hi in zip(x, h)]
