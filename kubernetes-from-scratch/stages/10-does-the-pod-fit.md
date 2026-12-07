# Stage 10: Does the pod fit?

**Edit:** `scheduler.py` → `fits`

## Context

The first filter: the pod's requests must fit in what is free. Limits are not checked, which is how a node gets overcommitted.

## Your task

In scheduler.py, write fits(pod, node, pods): True when both cpu and memory requests are at most what node_free reports. Exactly filling the node fits.

## Example edit

```python
return cpu <= free_cpu and memory <= free_memory
```

## Predict

> Does a pod with a 64-core limit and a 1-core request fit on a 4-core node?

## Check

```bash
forja test kubernetes-from-scratch --stage 10
```

Next: `forja stage kubernetes-from-scratch 11`
