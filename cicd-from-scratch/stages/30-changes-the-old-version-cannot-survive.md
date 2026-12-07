# Stage 30: Changes the old version cannot survive

**Edit:** `migrate.py` → `unsafe_ops`

## Context

During a rolling deploy the old code still runs against the new schema. Dropping or renaming a column it uses breaks it at once; so does a NOT NULL column it does not fill.

## Your task

In migrate.py, write unsafe_ops(ops, in_use): the indexes of drop_column and rename_column on a (table, column) in use, and of add_column that is not nullable and has no default.

## Example edit

```python
if item["op"] in ("drop_column", "rename_column") and column in in_use:
```

## Predict

> How do you rename a column without downtime?

## Check

```bash
forja test cicd-from-scratch --stage 30
```

Next: `forja stage cicd-from-scratch 31`
