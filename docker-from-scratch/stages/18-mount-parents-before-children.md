# Stage 18: Mount parents before children

**Edit:** `namespaces.py` → `mount_order`

## Context

Before the process starts, the runtime builds its mount table. Mount /data/cache and then /data, and the second one hides the first.

## Your task

In namespaces.py, write mount_order(mounts): the mount dicts sorted by number of path components, then by path. _parts() is provided.

## Example edit

```python
key=lambda item: (len(_parts(item["path"])), item["path"])
```

## Predict

> Which must be mounted first, /data or /data/cache?

## Check

```bash
forja test docker-from-scratch --stage 18
```

Next: `forja stage docker-from-scratch 19`
