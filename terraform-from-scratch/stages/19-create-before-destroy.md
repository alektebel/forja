# Stage 19: Create before destroy

**Edit:** `apply.py` → `create_replacement`

## Context

To replace without downtime the new copy is made while the old one still serves. The state must keep hold of the old id, or it leaks.

## Your task

In apply.py, write create_replacement(cloud, state, config, variables, address): remember the old id, create as usual, and store the old id under "deposed" in the new entry.

## Example edit

```python
state[address]["deposed"] = old
```

## Predict

> After this step, how many instances exist?

## Check

```bash
forja test terraform-from-scratch --stage 19
```

Next: `forja stage terraform-from-scratch 20`
