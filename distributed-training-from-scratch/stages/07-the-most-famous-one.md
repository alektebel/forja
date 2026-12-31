# Stage 7: The most famous one

**Edit:** `talk.py` → `all_reduce`

## Context

Everybody has a gradient, and everybody needs the sum. This function is called all-reduce, and most of the traffic in a training cluster is this. You already have both halves.

## Your task

Return the sum of all x on every machine. x is a vector.

## Example

```python
>>> cluster = Cluster(4)
>>> cluster.run(all_reduce, np.ones(100))[2].sum()
np.float64(400.0)
>>> cluster.sent
[150, 150, 150, 150]
```

## Predict

> With 1000 machines in place of 4, how many numbers would each one send?

## Check

```bash
forja test distributed-training-from-scratch --stage 7
```

Next: `forja stage distributed-training-from-scratch 8`
