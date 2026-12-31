# Stage 10: Share in whole pieces

**Edit:** `speed.py` → `shares`

## Context

Split the work in proportion: by speed for compute, by memory for what must be kept. Layers come whole, and they must add up.

## Your task

Give each weight int(total * w / sum(weights)) pieces. Then give one more to each of the largest remainders until all `total` are given (equal remainders: the earlier one first). Return the list.

## Example

```python
>>> shares([16, 8], 24)
[16, 8]
```

## Predict

> Memory says 16 : 8, speed says 1.2 : 1.0. Which wins, and when?

## Check

```bash
forja test two-gpus-from-scratch --stage 10
```

You finished the course.
