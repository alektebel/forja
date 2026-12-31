# Stage 32: Only my piece

**Edit:** `shards.py` → `close_layer`

## Context

On the way back, a layer has its whole gradient, from my rows only. Others have it from their rows. I need the mean, but only for my piece.

## Your task

grad is the dict of arrays of one layer. Return your piece of the mean gradient, as a vector.

## Example

```python
>>> grads = [{"a": np.array([[1.0, 2.0]])}, {"a": np.array([[3.0, 6.0]])}]
>>> Cluster(2).run(close_layer, Each(grads))
[array([2.]), array([4.])]
```

## Predict

> open_layer collects, and close_layer adds. Which two functions from talk.py are behind them?

## Check

```bash
forja test distributed-training-from-scratch --stage 32
```

Next: `forja stage distributed-training-from-scratch 33`
