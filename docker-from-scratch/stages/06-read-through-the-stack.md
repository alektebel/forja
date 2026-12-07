# Stage 6: Read through the stack

**Edit:** `overlay.py` → `read`

## Context

A container's root is an overlay: its own writable directory on top of the image's read-only ones. A read takes the first copy it finds from the top.

## Your task

In overlay.py, write read(mount, path): the upper directory first, then the lowers from the last to the first. None in the upper directory, or a path found nowhere, raises FileNotFoundError.

## Example edit

```python
for lower in reversed(mount["lowers"]):
```

## Predict

> A file is in the image and was never touched. Which directory serves it?

## Check

```bash
forja test docker-from-scratch --stage 6
```

Next: `forja stage docker-from-scratch 7`
