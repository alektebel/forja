# Stage 12: The whole plan, orphans included

**Edit:** `plan.py` → `plan`

## Context

A resource in the state with no block in the configuration is an orphan. Removing a block is how you ask for a deletion.

## Your task

In plan.py, write plan(config, state, schemas, variables): plan_changes, followed by ("delete", address) for every orphan in delete_order.

## Example edit

```python
orphans = [address for address in state if address not in config]
```

## Predict

> What does planning an empty configuration against a full state produce?

## Check

```bash
forja test terraform-from-scratch --stage 12
```

Next: `forja stage terraform-from-scratch 13`
