# Stage 8: A full selector

**Edit:** `labels.py` → `selects`

## Context

A selector is the AND of its matchLabels and every matchExpressions term. An empty selector matches every object; no selector matches none.

## Your task

In labels.py, write selects(selector, labels). Both keys are optional. {} matches everything and None matches nothing.

## Example edit

```python
if selector is None:
    return False
```

## Predict

> What does an empty selector {} select?

## Check

```bash
forja test kubernetes-from-scratch --stage 8
```

Next: `forja stage kubernetes-from-scratch 9`
