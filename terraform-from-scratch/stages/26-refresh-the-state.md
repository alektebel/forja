# Stage 26: Refresh the state

**Edit:** `statefile.py` → `refresh`

## Context

Before planning, the state is brought up to date with reality. Then the plan compares the configuration with what truly exists, and puts hand edits back.

## Your task

In statefile.py, write refresh(cloud, state): a copy of the state without the deleted resources and with the cloud's current attributes for the drifted ones.

## Example edit

```python
fresh[address]["attrs"] = cloud.read(state[address]["id"])
```

## Predict

> Does refresh change anything in the cloud?

## Check

```bash
forja test terraform-from-scratch --stage 26
```

Next: `forja stage terraform-from-scratch 27`
