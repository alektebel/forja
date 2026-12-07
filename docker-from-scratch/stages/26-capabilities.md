# Stage 26: Capabilities

**Edit:** `security.py` → `effective_caps`

## Context

Root's power is split into capabilities, and a container gets a short default list. Dropping ALL and adding back the one you need is the cheapest hardening there is.

## Your task

In security.py, write effective_caps(add, drop): sorted names. ALL in add: everything minus drop. Else ALL in drop: only add. Else defaults plus add, minus drop. Unknown name: ValueError.

## Example edit

```python
caps = (set(DEFAULT_CAPS) | set(add)) - set(drop)
```

## Predict

> --cap-drop ALL --cap-add NET_BIND_SERVICE: how many capabilities are left?

## Check

```bash
forja test docker-from-scratch --stage 26
```

Next: `forja stage docker-from-scratch 27`
