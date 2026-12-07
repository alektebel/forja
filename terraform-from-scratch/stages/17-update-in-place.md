# Stage 17: Update in place

**Edit:** `apply.py` → `update`

## Context

An update keeps the resource and its id and changes what can be changed live.

## Your task

In apply.py, write update(cloud, state, config, variables, address): resolve the attrs, call cloud.update with the id in the state, store the returned attributes and the current deps.

## Example edit

```python
state[address]["attrs"] = cloud.update(state[address]["id"], attrs)
```

## Predict

> Does an update change the resource's id?

## Check

```bash
forja test terraform-from-scratch --stage 17
```

Next: `forja stage terraform-from-scratch 18`
