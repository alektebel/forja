# Stage 18: Delete, then forget

**Edit:** `apply.py` → `delete`

## Context

The order of the two lines matters. If the state forgets a resource the cloud refused to delete, that resource is orphaned for real: it costs money and nobody tracks it.

## Your task

In apply.py, write delete(cloud, state, address): call cloud.delete with the id, and remove the address from the state only after that succeeded.

## Example edit

```python
cloud.delete(state[address]["id"])
del state[address]
```

## Predict

> The cloud refuses the delete. What should the state say?

## Check

```bash
forja test terraform-from-scratch --stage 18
```

Next: `forja stage terraform-from-scratch 19`
