# Stage 38: A step size for each weight

**Edit:** `train.py` → `adam`

## Context

Some weights get tiny gradients and others huge ones. Adam remembers how large each weight's gradients usually are and gives it a step that fits.

## Your task

Compute new m = b1 * m + (1 - b1) * grad, and new v the same way with b2 and the squared grad. The direction is m / (1 - b1 ** t) over sqrt(v / (1 - b2 ** t)) + eps. Return direction, new m, new v.

## Example

```python
>>> adam(np.array([0.001]), 0.0, 0.0, 1)[0]
array([1.])  (almost)
```

## Predict

> On step 1 one gradient is 0.001 and another is 100. Which weight moves more?

## Check

```bash
forja test llm-from-scratch --stage 38
```

Next: `forja stage llm-from-scratch 39`
