# Stage 7: Set-based expressions

**Edit:** `labels.py` → `match_expression`

## Context

matchExpressions adds four operators. The one that surprises people is NotIn: it matches an object that does not have the key at all.

## Your task

In labels.py, write match_expression(expr, labels) for the operators In, NotIn, Exists and DoesNotExist. Raise ValueError for any other operator.

## Example edit

```python
if operator == "NotIn":
    return key not in labels or labels[key] not in values
```

## Predict

> Does env NotIn [prod] match a pod with no env label?

## Check

```bash
forja test kubernetes-from-scratch --stage 7
```

Next: `forja stage kubernetes-from-scratch 8`
