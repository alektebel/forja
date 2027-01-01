# Stage 37: Numbers to codes

**Edit:** `quant.py` → `quantize`

## Context

A vector added after the fit can fall outside the range. Cast to a byte, 256 wraps round to 0: the largest value becomes the smallest, with no error.

## Your task

Return a tuple of ints: round((x - lo) / step) for each number, clamped to 0..255.

## Example

```python
>>> quantize((0.5, 9.0), (0.0, 0.0), (0.25, 1.0))
(2, 9)
```

## Predict

> lo 0, step 1: what is the code of 300?

## Check

```bash
forja test vector-index-from-scratch --stage 37
```

Next: `forja stage vector-index-from-scratch 38`
