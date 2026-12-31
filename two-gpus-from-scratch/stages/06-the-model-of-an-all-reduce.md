# Stage 6: The model of an all-reduce

**Edit:** `collective.py` → `ring_time`

## Context

A ring all-reduce of p ranks takes 2 (p - 1) steps: half to add the pieces (reduce-scatter), half to share them (all-gather). Each step sends one piece of nbytes / p.

## Your task

Return 2 * (ranks - 1) * (alpha + beta * nbytes / ranks).

## Example

```python
>>> ring_time(1000, 2, 1.0, 0.01)
12.0
```

## Predict

> With 2 ranks, how many bytes does each one send in all, for nbytes of gradients?

## Check

```bash
forja test two-gpus-from-scratch --stage 6
```

Next: `forja stage two-gpus-from-scratch 7`
