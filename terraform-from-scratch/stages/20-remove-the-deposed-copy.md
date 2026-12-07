# Stage 20: Remove the deposed copy

**Edit:** `apply.py` → `delete_deposed`

## Context

Once everything points at the new resource the old one can go. If the delete fails the marker stays, so the next run tries again.

## Your task

In apply.py, write delete_deposed(cloud, state, address): delete the id stored under "deposed", then remove that key.

## Example edit

```python
cloud.delete(state[address]["deposed"])
del state[address]["deposed"]
```

## Predict

> The delete fails. Should the deposed marker be cleared?

## Check

```bash
forja test terraform-from-scratch --stage 20
```

Next: `forja stage terraform-from-scratch 21`
