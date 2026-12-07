# Stage 29: Which migrations are pending

**Edit:** `migrate.py` → `pending`

## Context

A migration tool compares the files in the repository with the table of what already ran. An applied migration that was edited or deleted means the database no longer matches the code.

## Your task

In migrate.py, write pending(migrations, applied): the ids not yet applied, in order. ValueError when an applied one is missing, has another checksum, or an unapplied id is below the highest applied id.

## Example edit

```python
if known[item["id"]] != item["checksum"]:
    raise ValueError(...)
```

## Predict

> Someone fixes a typo inside a migration that already ran in production. What should the tool do?

## Check

```bash
forja test cicd-from-scratch --stage 29
```

Next: `forja stage cicd-from-scratch 30`
