"""int8 scalar quantization: four bytes a number become one.

Each dimension gets its own range, from the smallest to the largest value in the data.
The range is cut into 255 steps, and each number is stored as the step it falls on, 0..255.

DESIGN DECISION — wrap, or clamp?
  A number outside the fitted range (a vector added later) gives a code below 0 or above
  255. Cast to a byte, 256 wraps round to 0: the largest value becomes the smallest, with
  no error. CHOSEN: clamp to 0..255; the error is then at most the distance to the edge.

DESIGN DECISION — quantize the query too?
  The query is not stored, so it costs nothing to keep it exact. Quantizing it adds a
  second rounding error, and clamps any query value outside the data's range. CHOSEN:
  asymmetric distance: the exact query against the restored stored vectors.
"""

from exact import scan


def fit_int8(vectors):
    """(lo, step) per dimension: lo is the smallest value, step = (largest - lo) / 255."""
    rows = list(vectors)
    lo = tuple(min(xs) for xs in zip(*rows))
    hi = tuple(max(xs) for xs in zip(*rows))
    return lo, tuple((h - l) / 255 or 1.0 for l, h in zip(lo, hi))


def quantize(v, lo, step):
    """The code of each number: round((x - lo) / step), clamped to 0..255."""
    return tuple(min(255, max(0, round((x - l) / s))) for x, l, s in zip(v, lo, step))


def dequantize(codes, lo, step):
    """The numbers the codes stand for: lo + code * step."""
    return tuple(l + c * s for c, l, s in zip(codes, lo, step))


def int8_index(vectors):
    """{"lo", "step", "codes": {key: codes}} for a dict of vectors. (Given.)"""
    lo, step = fit_int8(vectors.values())
    return {"lo": lo, "step": step,
            "codes": {key: quantize(v, lo, step) for key, v in vectors.items()}}


def int8_bytes(dim):
    """Bytes per vector: one byte a number (lo and step are shared by all). (Given.)"""
    return dim


def int8_search(index, query, k, score):
    """The k best (key, score) rows: the exact query against each restored vector."""
    restored = {key: dequantize(c, index["lo"], index["step"]) for key, c in index["codes"].items()}
    return scan(query, restored, k, score)


if __name__ == "__main__":
    import world
    from exact import dot, exact_gold, mean_recall
    vectors = world.corpus(1000, 16, 20, seed=3)
    qs = world.queries(30, 16, 20, seed=3)
    index = int8_index(vectors)
    gold = exact_gold(vectors, qs, 10, dot)
    r = mean_recall(lambda q, k: int8_search(index, q, k, dot), qs, gold, 10)
    print(f"int8: recall@10 {r:.3f} at {int8_bytes(16)} bytes a vector (float32: {16 * 4})")
