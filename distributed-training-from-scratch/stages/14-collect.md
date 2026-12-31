# Stage 14: Collect

**Edit:** `one.py` → `add`

## Context

Often you have gradients from two parts of the work, and need one. Each part counts with its share: a part with half of the rows counts one half.

## Your task

Return grads + more * share, as a new list of dicts. Do not change the old ones.

## Example

```python
>>> add([{"w": np.array([1.0, 2.0])}], [{"w": np.array([10.0, 10.0])}], 0.5)
[{'w': array([6., 7.])}]
```

## Predict

> Why is it dangerous to write a += b here?

## Check

```bash
forja test distributed-training-from-scratch --stage 14
```

Next: `forja stage distributed-training-from-scratch 15`
