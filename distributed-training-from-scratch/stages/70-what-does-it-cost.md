# Stage 70: What does it cost?

**Edit:** `budget.py` → `memory`

## Context

You know four ways to share memory. Now count, before you rent the machines. For each weight there are four numbers: the weight, its gradient, m and v.

## Your task

copies: 4 whole. share_update: m and v in pieces. share_gradient: the gradient too. shards: all four in pieces, and two open layers of the largest size: one works while the next one comes; going back, a layer and its gradient. A piece is all weights / machines, rounded up. Return the numbers that one machine keeps.

## Not in this stage

- What the layers save for the way back is not counted. Often it is the largest part.

## Example

```python
>>> [memory([10, 40, 50], 4, way) for way in WAYS]
[400, 250, 175, 200]
```

## Predict

> Why does shards need the most here, and when does it need the least?

## Check

```bash
forja test distributed-training-from-scratch --stage 70
```

Next: `forja stage distributed-training-from-scratch 71`
