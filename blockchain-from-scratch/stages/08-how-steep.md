# Stage 8: How steep

**Edit:** `keys.py` → `slope`

## Context

You will add two points by drawing a line through them. So first: how steep is that line? If both are the same point, take the line that only touches the curve there.

## Your task

Two points: (y2 - y1) / (x2 - x1). The same point: 3 * x * x / (2 * y). All modulo P. A division by d is a multiplication by pow(d, -1, P). Return a number from 0 to P - 1.

## Example

```python
>>> slope((1, 2), (3, 8))
3
>>> slope((3, 8), (1, 2))
3
```

## Predict

> Why can you not simply use / here?

## Check

```bash
forja test blockchain-from-scratch --stage 8
```

Next: `forja stage blockchain-from-scratch 9`
