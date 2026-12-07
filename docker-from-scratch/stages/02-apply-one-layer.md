# Stage 2: Apply one layer

**Edit:** `layers.py` → `apply_layer`

## Context

Unpacking an image is applying its layers one on top of another: removals first, then the layer's own files.

## Your task

In layers.py, write apply_layer(fs, layer): a new dict. A delete removes the path and everything under it; an opaque marker removes everything under its directory; then write the ordinary files. No whiteout entry stays in the result.

## Example edit

```python
if existing.startswith(prefix) or (kind == "delete" and existing == name):
```

## Predict

> A layer deletes d. What happens to the file dd/c?

## Check

```bash
forja test docker-from-scratch --stage 2
```

Next: `forja stage docker-from-scratch 3`
