# Stage 16: The allowed failure fraction

**Edit:** `metrics.py` → `SLO.allowed_failure_fraction`

## Context

The error budget starts here: what the target leaves over.

## Your task

In metrics.py, write the allowed_failure_fraction property: 1 - target.

## Example edit

```python
return 1 - self.target
```

## Predict

> A 99.9% target allows what fraction of requests to be bad?

## Check

```bash
forja test deploy-and-debug --stage 16
```

Next: `forja stage deploy-and-debug 17`
