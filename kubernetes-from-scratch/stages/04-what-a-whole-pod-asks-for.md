# Stage 4: What a whole pod asks for

**Edit:** `quantity.py` → `pod_requests`

## Context

Containers in a pod run at the same time, so their requests add up. Init containers run one after another before them, so only the biggest one matters.

## Your task

In quantity.py, write pod_requests(pod): (millicores, bytes). Sum the containers, then take the larger of that sum and each init container, for cpu and memory separately.

## Example edit

```python
cpu, memory = max(cpu, c), max(memory, m)
```

## Predict

> Two 250m containers and one 2-core init container: what does the pod request?

## Check

```bash
forja test kubernetes-from-scratch --stage 4
```

Next: `forja stage kubernetes-from-scratch 5`
