# Stage 31: Only for a moment

**Edit:** `shards.py` → `open_layer`

## Context

A layer cannot work with a quarter of its weights. So just before it works, all machines put their pieces together, and right after that they throw the whole away.

## Your task

piece is your piece of one layer, and shape is the dict with the shapes of its arrays. Return the dict with the whole arrays.

## Example

```python
>>> Cluster(2).run(open_layer, Each([np.array([1, 2]), np.array([3])]), {"a": (1, 2), "b": (1,)})[1]
{'a': array([[1, 2]]), 'b': array([3])}
```

## Predict

> How often is each layer opened in one training step?

## Check

```bash
forja test distributed-training-from-scratch --stage 31
```

Next: `forja stage distributed-training-from-scratch 32`
