# Stage 30: Nobody has everything

**Edit:** `shards.py` → `cut`

## Context

The last step of ZeRO, called FSDP in PyTorch: the weights are cut too. Now a model can be larger than the memory of any machine.

## Your task

Return a list with one vector for each layer: the piece of machine `rank` of that layer's flat weights. Copy it, so that the large array can go.

## Example

```python
>>> params = [{"a": np.arange(4)}, {"b": np.arange(10, 13)}]
>>> cut(params, 0, 2), cut(params, 1, 2)
([array([0, 1]), array([10, 11])], [array([2, 3]), array([12])])
```

## Predict

> Why not cut the whole model once, so that machine 0 gets the first layers?

## Check

```bash
forja test distributed-training-from-scratch --stage 30
```

Next: `forja stage distributed-training-from-scratch 31`
