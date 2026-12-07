# Stage 31: docker run

**Edit:** `runtime.py` → `create_container`

## Context

Starting a container is every earlier file in order: shared root filesystem, overlay, mount table, capabilities, cgroup, and a process that is PID 1 of a new namespace.

## Your task

In runtime.py, write create_container(host, store, manifest_digest, spec): follow the docstring. Check the published ports before changing anything, and build the flattened root filesystem once per chain ID.

## Example edit

```python
if chain not in host["rootfs"]:
    host["rootfs"][chain] = flatten([unpack(store[name]) for name in names])
```

## Predict

> Ten containers of one image: how many copies of the image's files exist?

## Check

```bash
forja test docker-from-scratch --stage 31
```

You finished the course.
