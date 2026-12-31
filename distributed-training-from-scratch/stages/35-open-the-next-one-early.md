# Stage 35: Open the next one early

**Edit:** `shards.py` → `ahead`

## Context

While layer 3 works, the network is quiet. In this time, layer 4 can already come. Then nobody has to wait for it.

## Your task

The same as forward. But start open_layer for the first layer before the loop. In the loop: await the weights that are coming, start open_layer for the next layer, if there is one, and only then let this layer work.

## Example

```python
>>> layers, params = small(); x, y = examples(8, 12)
>>> pieces, cluster = Each([cut(params, rank, 3) for rank in range(3)]), Cluster(3)
>>> _ = cluster.run(forward, layers, pieces, shapes(params), x); slow = cluster.now
>>> _ = cluster.run(ahead, layers, pieces, shapes(params), x); cluster.now < slow
True
```

## Predict

> How many layers are whole at the same time now?

## Check

```bash
forja test distributed-training-from-scratch --stage 35
```

Next: `forja stage distributed-training-from-scratch 36`
