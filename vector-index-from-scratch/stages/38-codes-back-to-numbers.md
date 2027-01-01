# Stage 38: Codes back to numbers

**Edit:** `quant.py` → `dequantize`

## Context

To score a stored vector, turn its codes back into numbers. The result is close to the original, not equal: that is the price of 1 byte instead of 4.

## Your task

Return a tuple: lo + code * step for each code.

## Example

```python
>>> dequantize((2, 9), (0.0, 0.0), (0.25, 1.0))
(0.5, 9.0)
```

## Predict

> At most how far is a restored number from the original, inside the range?

## Check

```bash
forja test vector-index-from-scratch --stage 38
```

Next: `forja stage vector-index-from-scratch 39`
