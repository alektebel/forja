# Stage 41: Scale down slowly

**Edit:** `hpa.py` → `stabilize`

## Context

Load dips for a minute and comes back. The autoscaler remembers its recent recommendations and uses the highest, so it scales up at once and down only after a quiet window.

## Your task

In hpa.py, write stabilize(history, now, window=300): the highest recommendation among the (second, value) entries with now - window <= second <= now.

## Example edit

```python
return max(value for second, value in history if now - window <= second <= now)
```

## Predict

> The recommendation dropped from 8 to 2 one minute ago. How many replicas run?

## Check

```bash
forja test kubernetes-from-scratch --stage 41
```

Next: `forja stage kubernetes-from-scratch 42`
