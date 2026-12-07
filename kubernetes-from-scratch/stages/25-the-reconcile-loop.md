# Stage 25: The reconcile loop

**Edit:** `replicaset.py` → `reconcile_rs`

## Context

This is the pattern every controller follows: observe, compare with the desired state, act on the difference. It keeps no memory, so it heals anything.

## Your task

In replicaset.py, write reconcile_rs(rs, pods): [("create", n)] when pods are missing, one ("delete", name) per extra pod in deletion_order, and [] when the count is right.

## Example edit

```python
diff = rs["replicas"] - len(mine)
```

## Predict

> You delete a pod by hand. What does the next pass return?

## Check

```bash
forja test kubernetes-from-scratch --stage 25
```

Next: `forja stage kubernetes-from-scratch 26`
