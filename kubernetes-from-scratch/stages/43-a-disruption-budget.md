# Stage 43: A disruption budget

**Edit:** `disruption.py` → `disruptions_allowed`

## Context

A PodDisruptionBudget is how an application says how many of its pods may be taken away on purpose, for a node upgrade for example.

## Your task

In disruption.py, write disruptions_allowed(pdb, pods): healthy covered pods minus the number that must stay, never below 0. Handle min_available and max_unavailable, as ints or percentages that round up.

## Example edit

```python
return max(0, healthy - needed)
```

## Predict

> minAvailable 2, three pods, one of them not ready. How many evictions are allowed?

## Check

```bash
forja test kubernetes-from-scratch --stage 43
```

Next: `forja stage kubernetes-from-scratch 44`
