# Stage 12: Filter the nodes

**Edit:** `scheduler.py` → `feasible`

## Context

Filtering is every hard rule at once: cordoned nodes, node selectors, taints, and capacity. What is left is where the pod could run.

## Your task

In scheduler.py, write feasible(pod, nodes, pods): the names of nodes that are schedulable, satisfy node_selector, have no untolerated NoSchedule or NoExecute taint, and fit the pod. Keep the input order.

## Example edit

```python
if not match_labels(pod["node_selector"], node["labels"]):
    continue
```

## Predict

> Does a PreferNoSchedule taint remove a node from the list?

## Check

```bash
forja test kubernetes-from-scratch --stage 12
```

Next: `forja stage kubernetes-from-scratch 13`
