# Stage 1: How a layer deletes a file

**Edit:** `layers.py` → `whiteout_target`

## Context

A layer can only add entries, so a deletion is an entry too: an empty file named .wh.<name>. The file it hides is still in the layer below.

## Your task

In layers.py, write whiteout_target(path): ("delete", path of the hidden file), ("opaque", directory) for a name of exactly .wh..wh..opq, or None for an ordinary file. Look at the last path component only.

## Example edit

```python
head, _, name = path.rpartition("/")
```

## Predict

> You RUN rm secret.key in a later step. Is the key still in the image?

## Check

```bash
forja test docker-from-scratch --stage 1
```

Next: `forja stage docker-from-scratch 2`
