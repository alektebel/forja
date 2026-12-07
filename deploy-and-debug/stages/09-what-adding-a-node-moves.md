# Stage 9: What adding a node moves

**Edit:** `capacity.py` → `rebalance_cost`

## Context

With consistent hashing a new node takes only its share of the keys. That share is the cost of scaling out.

## Your task

In capacity.py, write rebalance_cost: fraction_moved = adding / (num_nodes + adding), keys_moved, keys_per_node_before and keys_per_node_after.

## Example edit

```python
fraction = adding / (num_nodes + adding)
```

## Predict

> Adding a 5th node to a 4-node ring moves what fraction of the keys?

## Check

```bash
forja test deploy-and-debug --stage 9
```

Next: `forja stage deploy-and-debug 10`
