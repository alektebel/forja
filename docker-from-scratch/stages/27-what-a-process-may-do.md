# Stage 27: What a process may do

**Edit:** `security.py` → `permitted`

## Context

A capability the container has is only held by root inside it. Switch to a non-root user and binding port 80 stops working.

## Your task

In security.py, write permitted(container, action, port=None): True for a privileged container; otherwise uid 0 holds the container's caps and any other user holds none. bind needs NET_BIND_SERVICE below port 1024; other actions need REQUIRES[action].

## Example edit

```python
held = set(container["caps"]) if container["user"] == 0 else set()
```

## Predict

> Your image sets USER app and listens on port 80. Does it start?

## Check

```bash
forja test docker-from-scratch --stage 27
```

Next: `forja stage docker-from-scratch 28`
