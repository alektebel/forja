# Stage 7: Write only to the upper directory

**Edit:** `overlay.py` → `write`

## Context

The image is shared by every container made from it. A write goes to the container's own upper directory and nowhere else.

## Your task

In overlay.py, write write(mount, path, data): store the data in mount["upper"]. Never modify a lower.

## Example edit

```python
mount["upper"][path] = data
```

## Predict

> One container edits /etc/passwd. What does a second container of the same image see?

## Check

```bash
forja test docker-from-scratch --stage 7
```

Next: `forja stage docker-from-scratch 8`
