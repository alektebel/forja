# Stage 7: The number nccl-tests prints

**Edit:** `collective.py` → `bus_bandwidth`

## Context

bytes / seconds (algbw) depends on the number of ranks. nccl-tests also prints busbw: what each link carried, which you can put next to the link's own speed.

## Your task

Return nbytes / seconds * 2 * (ranks - 1) / ranks: the busbw of an all-reduce.

## Example

```python
>>> bus_bandwidth(8e9, 2.0, 4)
6000000000.0
```

## Predict

> With 2 ranks, how do algbw and busbw compare?

## Check

```bash
forja test two-gpus-from-scratch --stage 7
```

Next: `forja stage two-gpus-from-scratch 8`
