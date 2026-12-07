# Stage 8: Disk per node

**Edit:** `capacity.py` → `storage_per_node`

## Context

Replication multiplies the data by N, and compaction needs spare room to write its output before deleting its input.

## Your task

In capacity.py, write storage_per_node: keys x bytes x N x compaction_overhead / num_nodes, in GiB.

## Example edit

```python
return (replicated * compaction_overhead) / num_nodes / BYTES_PER_GIB
```

## Predict

> 500M keys of 1 KiB, N=3, on 6 nodes: more or less than 300 GiB each?

## Check

```bash
forja test deploy-and-debug --stage 8
```

Next: `forja stage deploy-and-debug 9`
