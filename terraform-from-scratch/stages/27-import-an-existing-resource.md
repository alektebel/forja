# Stage 27: Import an existing resource

**Edit:** `statefile.py` → `import_resource`

## Context

Infrastructure made by hand can be adopted. Import writes the state only, and it has to refuse anything that would put one real resource under two addresses.

## Your task

In statefile.py, write import_resource(cloud, state, config, address, ident): record the resource after the five checks in the docstring.

## Example edit

```python
if any(entry["id"] == ident for entry in state.values()):
```

## Predict

> What happens later if the same real bucket is in the state under two addresses?

## Check

```bash
forja test terraform-from-scratch --stage 27
```

Next: `forja stage terraform-from-scratch 28`
