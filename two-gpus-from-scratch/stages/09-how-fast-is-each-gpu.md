# Stage 9: How fast is each GPU?

**Edit:** `speed.py` → `matmul_rate`

## Context

Your two GPUs are not the same. Before you share work, measure each: an n x n matmul has n^3 multiplies and n^3 adds.

## Your task

Return 2 * n ** 3 / seconds: floating point operations per second.

## Example

```python
>>> matmul_rate(1000, 2.0)
1000000000.0
```

## Predict

> A 4096 matmul takes 11 ms on one GPU and 13 ms on the other. Out of 24 layers, how many for each?

## Check

```bash
forja test two-gpus-from-scratch --stage 9
```

Next: `forja stage two-gpus-from-scratch 10`
