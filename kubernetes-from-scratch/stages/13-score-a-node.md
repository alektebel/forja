# Stage 13: Score a node

**Edit:** `scheduler.py` → `score`

## Context

Among feasible nodes the default plugin prefers the emptiest one, which spreads pods out. The score is the free share after placing the pod.

## Your task

In scheduler.py, write score(pod, node, pods): for cpu and memory compute (free after placing the pod) * 100 // allocatable, then add the two and floor-divide by 2.

## Example edit

```python
return (cpu_score + memory_score) // 2
```

## Predict

> A pod asking for a quarter of an empty node: what is the score?

## Check

```bash
forja test kubernetes-from-scratch --stage 13
```

Next: `forja stage kubernetes-from-scratch 14`
