# Stage 28: Half of the way

**Edit:** `shards.py` → `share_gradient`

## Context

If you update only your piece, you need only your piece of the gradient. all_reduce does too much. This is the second step of ZeRO, and it sends half as much.

## Your task

flat is your whole gradient. Return your piece of the mean over all machines.

## Example

```python
>>> Cluster(2).run(share_gradient, Each([np.array([1.0, 2]), np.array([3.0, 6])]))
[array([2.]), array([4.])]
```

## Predict

> How many numbers does each machine send now, compared with all_reduce?

## Check

```bash
forja test distributed-training-from-scratch --stage 28
```

Next: `forja stage distributed-training-from-scratch 29`
