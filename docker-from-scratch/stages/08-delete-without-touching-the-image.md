# Stage 8: Delete without touching the image

**Edit:** `overlay.py` → `remove`

## Context

A container cannot remove a file from a read-only lower. It records a marker in its upper directory that hides the file.

## Your task

In overlay.py, write remove(mount, path): FileNotFoundError if the path cannot be read; None in the upper directory if any lower has the path; otherwise just drop it from the upper directory.

## Example edit

```python
if any(path in lower for lower in mount["lowers"]):
    mount["upper"][path] = None
```

## Predict

> You delete a 500 MB file that came with the image. How much disk is freed?

## Check

```bash
forja test docker-from-scratch --stage 8
```

Next: `forja stage docker-from-scratch 9`
