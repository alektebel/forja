# Stage 3: An order that respects every need

**Edit:** `pipeline.py` → `topo_order`

## Context

A single runner needs one order in which every job comes after what it needs. Break ties by name so the order is the same every day.

## Your task

In pipeline.py, write topo_order(jobs): repeatedly take the ready job whose name sorts first. Raise ValueError when jobs are stuck.

## Example edit

```python
order.append(ready[0])
```

## Predict

> lint, test and docs need nothing. Which runs first?

## Check

```bash
forja test cicd-from-scratch --stage 3
```

Next: `forja stage cicd-from-scratch 4`
