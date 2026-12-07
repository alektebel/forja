# Stage 44: Drain a node

**Edit:** `disruption.py` → `drain`

## Context

kubectl drain evicts a node's pods one by one and asks the budget before each. Checking the budget once and evicting everything is how a maintenance window becomes an outage.

## Your task

In disruption.py, write drain(node_name, pods, pdbs): {"evicted", "blocked", "skipped"}. Go in name order, skip daemon pods, and recount every covering budget over the pods left before each eviction.

## Example edit

```python
remaining = [p for p in remaining if p is not item]
```

## Predict

> Three of four web pods are on the node and two must stay. How many get evicted?

## Check

```bash
forja test kubernetes-from-scratch --stage 44
```

Next: `forja stage kubernetes-from-scratch 45`
