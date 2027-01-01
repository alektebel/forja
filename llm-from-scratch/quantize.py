"""
Quantization: keep each weight in 8 or 4 bits instead of 32 or 16.

Writing one token reads every weight once. On a GPU that reading, not the arithmetic, sets
the speed, so a model in 4 bits writes up to 4x faster than in 16 and fits in a quarter of
the memory. The price: each weight is rounded to one of 255 (int8) or 15 (int4) steps.

Symmetric quantization: scale = max |w| / 127, q = round(w / scale), and w is about q * scale.
One large weight sets the scale for all that share it, so the rest get coarse steps. The fix
is smaller groups, each with its own scale: GPTQ and AWQ use groups of 128 weights in int4.

DESIGN DECISION — one scale for what?
  Per tensor: one number, and one outlier ruins the whole matrix.
  Per output channel (a column here, since x @ w): one scale per output, what int8 uses.
  Per group: `group` weights of a column share one; more scales, finer steps.
  CHOSEN: per column for int8, per group for int4, where 15 steps are too few to share.
DESIGN DECISION — what to quantize?
  CHOSEN: every matrix, the embedding table too; the norm gains (vectors) stay in float. Real
  recipes often keep the embeddings and the output layer in 16 bits.
"""

import copy

import numpy as np

from engine import leaves


def quantize8(w):
    """(rows, cols) -> (q, scale): q int8 = round(w / scale), scale (1, cols) = max |column| / 127.

    A column of zeros gets scale 1.
    """
    # TODO: stage 161: Eight bits per weight
    raise NotImplementedError("quantize8")


def dequantize(q, scale):
    """q * scale, with each row of scale used for len(q) // len(scale) rows of q in turn."""
    # TODO: stage 162: Back to numbers
    raise NotImplementedError("dequantize")


def quantize4(w, group=8):
    """Like quantize8 with 7 in place of 127, and one scale per `group` rows of each column.

    Returns q (rows, cols) int8 with values -7..7, and scale (rows // group, cols).
    """
    # TODO: stage 163: Four bits, in groups
    raise NotImplementedError("quantize4")


def quantize_model(params, quant):
    """A copy of params where every matrix is dequantize(*quant(matrix)). Vectors stay."""
    # TODO: stage 164: A whole model in few bits
    raise NotImplementedError("quantize_model")


def footprint(params, bits, group=None):
    """Bytes to store params: `bits` per matrix weight, plus 2 bytes per scale (one per column,
    or per `group` rows of a column); vectors stay at 4 bytes per number."""
    # TODO: stage 165: Bytes
    raise NotImplementedError("footprint")
