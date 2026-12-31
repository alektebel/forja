# Stage 12: One long vector

**Edit:** `one.py` → `flatten`

## Context

The weights are many small arrays. Each message costs waiting time, so nobody wants to send hundreds of them. One long vector is better.

## Your task

Return one vector with all numbers of all arrays: layer after layer, and in each layer in the order of its dict.

## Example

```python
>>> flatten([{"a": np.array([[1, 2], [3, 4]])}, {"b": np.array([5])}])
array([1, 2, 3, 4, 5])
```

## Predict

> Two machines have the same arrays, but in another order in their dicts. What goes wrong?

## Check

```bash
forja test distributed-training-from-scratch --stage 12
```

Next: `forja stage distributed-training-from-scratch 13`
