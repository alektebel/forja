# Stage 19: Which mount serves a path?

**Edit:** `namespaces.py` → `find_mount`

## Context

Writing to /data/cache/x goes to whichever mount is deepest above it. That decides whether the data survives the container.

## Your task

In namespaces.py, write find_mount(mounts, path): the mount whose path is the longest whole-component prefix of the path. LookupError when none covers it.

## Example edit

```python
if wanted[:len(point)] == point and (best is None or len(point) > best[0]):
```

## Predict

> Is /database/file inside the volume mounted at /data?

## Check

```bash
forja test docker-from-scratch --stage 19
```

Next: `forja stage docker-from-scratch 20`
