# Stage 1: Only 32 bits

**Edit:** `bits.py` → `wrap`

## Context

You will build two machines, and a compiler that writes programs for them. Their numbers have 32 bits. When a result is too large, the machine keeps the lowest 32 bits, and no error appears.

## Your task

Return what is left of `number` in 32 bits. After the largest value, 2**31 - 1, comes the smallest, -2**31, as on a clock.

## Example

```python
>>> wrap(2147483647)
2147483647
>>> wrap(2147483648)
-2147483648
```

## Predict

> A game counts your points on such a machine. What happens to the best player?

## Check

```bash
forja test compiler-and-vgpu --stage 1
```

Next: `forja stage compiler-and-vgpu 2`
