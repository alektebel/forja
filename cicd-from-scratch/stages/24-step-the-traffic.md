# Stage 24: Step the traffic

**Edit:** `rollout.py` → `next_weight`

## Context

A canary climbs a ladder of traffic shares. It goes up one step on a good verdict, stays on no data, and drops to zero on a bad one.

## Your task

In rollout.py, write next_weight(steps, weight, verdict): the next step above weight on promote (the last step stays), the same weight on wait, 0 on rollback.

## Example edit

```python
later = [step for step in steps if step > weight]
```

## Predict

> A rollback at 50%: back to 25%, or to 0?

## Check

```bash
forja test cicd-from-scratch --stage 24
```

Next: `forja stage cicd-from-scratch 25`
