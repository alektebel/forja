# Stage 11: Delete in reverse

**Edit:** `plan.py` → `delete_order`

## Context

The cloud refuses to delete a network that still has a subnet. Deletions run the dependency graph backwards, and they use the dependencies the state recorded, because the configuration may already be gone.

## Your task

In plan.py, write delete_order(state, addresses): the addresses ordered so that each goes before everything in its state deps, taking the free address that sorts first.

## Example edit

```python
if not any(address in state[other]["deps"] for other in left)
```

## Predict

> Where do the dependencies come from when the block has been deleted from the file?

## Check

```bash
forja test terraform-from-scratch --stage 11
```

Next: `forja stage terraform-from-scratch 12`
