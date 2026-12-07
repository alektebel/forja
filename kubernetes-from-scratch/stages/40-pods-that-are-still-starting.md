# Stage 40: Pods that are still starting

**Edit:** `hpa.py` → `recommend_with_unready`

## Context

During a scale-up the new pods are not ready and report nothing. Ignoring them makes the autoscaler ask for more on every pass, so it counts them as idle.

## Your task

In hpa.py, write recommend_with_unready(current, ready, unready, target, tolerance): follow the docstring. On a scale-up, recompute the ratio with the unready pods at 0 usage, and keep current if the need has gone.

## Example edit

```python
request += sum(item["request"] for item in unready)
```

## Predict

> 3 ready pods at 90%, 2 pods starting, target 50%. Scale up further?

## Check

```bash
forja test kubernetes-from-scratch --stage 40
```

Next: `forja stage kubernetes-from-scratch 41`
