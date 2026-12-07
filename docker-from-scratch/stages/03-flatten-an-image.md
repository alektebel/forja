# Stage 3: Flatten an image

**Edit:** `layers.py` → `flatten`

## Context

The filesystem a container starts from is every layer applied in order, bottom first.

## Your task

In layers.py, write flatten(layers): apply each layer in turn, starting from an empty filesystem.

## Example edit

```python
result = apply_layer(result, layer)
```

## Predict

> A whiteout sits in a layer below the file it names. Does it remove it?

## Check

```bash
forja test docker-from-scratch --stage 3
```

Next: `forja stage docker-from-scratch 4`
