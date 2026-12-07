# Stage 2: GPU memory left for the cache

**Edit:** `capacity.py` → `kv_cache_capacity`

## Context

The card holds the weights, the activations and some headroom. What is left is the KV cache, and that is what limits the batch.

## Your task

In capacity.py, write kv_cache_capacity: total x gpu_memory_utilization, minus weights, minus activations, never below 0.

## Example edit

```python
usable = total_gpu_gib * gpu_memory_utilization
```

## Predict

> An 80 GiB card at 0.90 with 16 GiB of weights and 2 GiB of activations leaves how much?

## Check

```bash
forja test deploy-and-debug --stage 2
```

Next: `forja stage deploy-and-debug 3`
