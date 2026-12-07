# Stage 14: Pick the node

**Edit:** `scheduler.py` → `schedule`

## Context

Scheduling ends with one decision. It has to be the same decision every time, or two schedulers would fight.

## Your task

In scheduler.py, write schedule(pod, nodes, pods): the feasible node with the highest score, ties to the name that sorts first, or None when no node is feasible.

## Example edit

```python
for node in sorted(nodes, key=lambda item: item["name"]):
```

## Predict

> Three empty identical nodes listed as n3, n1, n2: which one gets the pod?

## Check

```bash
forja test kubernetes-from-scratch --stage 14
```

Next: `forja stage kubernetes-from-scratch 15`
