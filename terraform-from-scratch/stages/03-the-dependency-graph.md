# Stage 3: The dependency graph

**Edit:** `refs.py` → `dependencies`

## Context

A resource depends on what it references, plus anything it lists in depends_on for the cases a reference cannot express.

## Your task

In refs.py, write dependencies(config): {address: sorted dependencies}. Raise ValueError when a dependency is not declared, or is the resource itself.

## Example edit

```python
needs = set(resource_refs(block["attrs"])) | set(block["depends_on"])
```

## Predict

> A block references a resource someone deleted from the file. When should that fail?

## Check

```bash
forja test terraform-from-scratch --stage 3
```

Next: `forja stage terraform-from-scratch 4`
