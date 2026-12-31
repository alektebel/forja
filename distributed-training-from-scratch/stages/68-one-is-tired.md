# Stage 68: One is tired

**Edit:** `survive.py` → `slow_ones`

## Context

All wait for the slowest machine in each step. One that is half as fast makes a cluster of 1000 half as fast. It gives no error either.

## Your task

seconds has the time of each machine for the same work. Return the ranks that need more than 1.5 times the median.

## Example

```python
>>> slow_ones([10, 11, 30, 10])
[2]
```

## Predict

> Why the median, and not the mean?

## Check

```bash
forja test distributed-training-from-scratch --stage 68
```

Next: `forja stage distributed-training-from-scratch 69`
