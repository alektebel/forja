# Stage 3: How many sequences fit

**Edit:** `capacity.py` → `max_concurrent_sequences`

## Context

The cache divided by the cost of one sequence is the ceiling on your batch size. It depends on the context length you size for.

## Your task

In capacity.py, write max_concurrent_sequences: floor(kv bytes / (bytes_per_token x avg_context_tokens)), as an int. ValueError for a context length that is not positive.

## Example edit

```python
return int((kv_gib * BYTES_PER_GIB) // per_seq)
```

## Predict

> 54 GiB of cache at 128 KiB per token: how many 2k-token sequences? How many at 32k?

## Check

```bash
forja test deploy-and-debug --stage 3
```

Next: `forja stage deploy-and-debug 4`
