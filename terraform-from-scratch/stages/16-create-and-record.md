# Stage 16: Create and record

**Edit:** `apply.py` → `create`

## Context

Apply resolves references again, now against a state that has the ids the plan could not know, then writes down what the cloud returned.

## Your task

In apply.py, write create(cloud, state, config, variables, address): resolve the attrs, refuse with ValueError if anything is still UNKNOWN, call cloud.create and store type, id, attrs and deps.

## Example edit

```python
made = cloud.create(block["type"], attrs)
```

## Predict

> At plan time the subnet's network_id was unknown. Where does it come from at apply time?

## Check

```bash
forja test terraform-from-scratch --stage 16
```

Next: `forja stage terraform-from-scratch 17`
