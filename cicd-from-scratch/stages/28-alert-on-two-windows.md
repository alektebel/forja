# Stage 28: Alert on two windows

**Edit:** `rollout.py` → `burn_alert`

## Context

One window is either too jumpy or too slow. Requiring a long window and a short one to both burn fast pages for real problems and stops when they stop.

## Your task

In rollout.py, write burn_alert(slo, long_window, short_window, threshold): True when the burn rate of both (errors, total) windows is above the threshold.

## Example edit

```python
burn_rate(slo, *long_window) > threshold
```

## Predict

> The last hour was bad but the last five minutes are clean. Page someone?

## Check

```bash
forja test cicd-from-scratch --stage 28
```

Next: `forja stage cicd-from-scratch 29`
