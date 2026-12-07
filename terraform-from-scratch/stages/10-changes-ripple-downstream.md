# Stage 10: Changes ripple downstream

**Edit:** `plan.py` → `plan_changes`

## Context

Replacing a resource gives it a new id. Everything that referenced the old id now references something unknown, so it changes too. That is how a one-line edit becomes a ten-resource plan.

## Your task

In plan.py, write plan_changes(config, state, schemas, variables): [(action, address)] in order, without noops. After a create or replace, put {"attrs": desired} in a view of the state so later references to its computed attributes are UNKNOWN.

## Example edit

```python
if verb in ("create", "replace"):
    view[address] = {"attrs": desired}
```

## Predict

> You change the network's CIDR. What happens to the instance inside it?

## Check

```bash
forja test terraform-from-scratch --stage 10
```

Next: `forja stage terraform-from-scratch 11`
