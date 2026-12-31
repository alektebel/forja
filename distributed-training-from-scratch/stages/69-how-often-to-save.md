# Stage 69: How often to save?

**Edit:** `survive.py` → `pause`

## Context

If you save too often, you lose time with saving. If you save too rarely, you lose much work when a machine breaks. Somewhere between them is the best.

## Your task

With a checkpoint every t, you lose save / t for writing, and on average half of t for each death: t / 2 / between. Find the t for which the sum is smallest, and return it as a formula.

## Example

```python
>>> pause(2, 100)
20.0
```

## Predict

> A cluster 100 times as large breaks 100 times as often. How much more often should it save?

## Check

```bash
forja test distributed-training-from-scratch --stage 69
```

Next: `forja stage distributed-training-from-scratch 70`
