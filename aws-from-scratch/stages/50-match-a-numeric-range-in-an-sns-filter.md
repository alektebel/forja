# Stage 50: Match a numeric range in an SNS filter

**Edit:** `sns.py` → `_value_matches`

## Context

A filter value can be {"numeric": [op, bound, ...]}: operator/bound pairs such as [">=", 0, "<", 10]. Every pair must hold. Boundaries are where filters silently drop messages.

## Your task

Extend _value_matches so a {"numeric": [...]} rule supports <, <=, >, >= and =, checking each operator/bound pair in turn.

## Predict

> Does amount=100 match [">", 100]? Does it match [">=", 100]?

## Check

```bash
forja test aws-from-scratch --stage 50
```

Next: `forja stage aws-from-scratch 51`
