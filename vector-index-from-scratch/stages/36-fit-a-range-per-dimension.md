# Stage 36: Fit a range per dimension

**Edit:** `quant.py` → `fit_int8`

## Context

int8 quantization stores each number as one byte, 0..255, instead of four. Each dimension gets its own range, from its smallest to its largest value.

## Your task

Return (lo, step) as tuples: lo is each dimension's smallest value, step its (largest - smallest) / 255, or 1.0 where all values are equal.

## Example

```python
>>> fit_int8([(0.0, 2.0), (51.0, 2.0)])
((0.0, 2.0), (0.2, 1.0))
```

## Predict

> Why not one range for all dimensions?

## Check

```bash
forja test vector-index-from-scratch --stage 36
```

Next: `forja stage vector-index-from-scratch 37`
