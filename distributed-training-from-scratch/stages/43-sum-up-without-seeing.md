# Stage 43: Sum up without seeing

**Edit:** `wide.py` → `log_sum`

## Context

The probability of a letter is exp(score) / the sum over all letters. But each machine has the scores of only a few letters. Sending all scores would be a lot. One number for each token is enough.

## Your task

scores has your columns. Return log(sum(exp(scores))) over all columns of all machines, for each token. First do it for your own columns, then all_gather, then again over the machines. Subtract the largest score before exp, and add it after log.

## Example

```python
>>> scores = Each([np.array([[1000.0, 1000.0]]), np.array([[1000.0, 1000.0]])])
>>> Cluster(2).run(log_sum, scores)[0].round(3)
array([1001.386])
```

## Predict

> Why does log(sum(exp(x))) of logs of sums give the log of the whole sum?

## Check

```bash
forja test distributed-training-from-scratch --stage 43
```

Next: `forja stage distributed-training-from-scratch 44`
