# Stage 21: Root that is not root

**Edit:** `namespaces.py` → `map_uid`

## Context

A user namespace maps user ids. Uid 0 inside can be uid 100000 outside, so a process that escapes the container is nobody on the host.

## Your task

In namespaces.py, write map_uid(uid_map, uid): for ranges (container_start, host_start, length), host_start plus the offset; 65534 when no range contains the uid.

## Example edit

```python
return outside + (uid - inside)
```

## Predict

> With the map (0, 100000, 65536), who is container root on the host?

## Check

```bash
forja test docker-from-scratch --stage 21
```

Next: `forja stage docker-from-scratch 22`
