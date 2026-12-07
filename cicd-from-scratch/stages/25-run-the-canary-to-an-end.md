# Stage 25: Run the canary to an end

**Edit:** `rollout.py` → `run_canary`

## Context

Automation means the loop ends by itself: promoted at full traffic, rolled back at the first bad verdict, or timed out if the data never arrives.

## Your task

In rollout.py, write run_canary(steps, observe, policy, max_checks=20): {"result", "history"}. Each check observes at the current weight, records (weight, verdict) and moves the weight.

## Example edit

```python
history.append((weight, verdict))
```

## Predict

> A canary gets 10 requests an hour. What should end it?

## Check

```bash
forja test cicd-from-scratch --stage 25
```

Next: `forja stage cicd-from-scratch 26`
