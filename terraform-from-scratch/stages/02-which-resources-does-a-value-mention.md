# Stage 2: Which resources does a value mention?

**Edit:** `refs.py` → `resource_refs`

## Context

References hide anywhere in a resource's attributes: in a tag, in a list of rules. Variables look the same but are not resources.

## Your task

In refs.py, write resource_refs(value): the sorted unique "type.name" addresses referenced in a string, list or dict of any depth. Leave out var.x.

## Example edit

```python
found.add(".".join(parts[:2]))
```

## Predict

> Is ${var.env} a dependency on a resource?

## Check

```bash
forja test terraform-from-scratch --stage 2
```

Next: `forja stage terraform-from-scratch 3`
