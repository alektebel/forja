# Stage 11: Taints and tolerations

**Edit:** `scheduler.py` → `tolerates`

## Context

A taint keeps pods off a node. A toleration is a pod's permission to ignore one taint. It lets the pod in; it does not send it there.

## Your task

In scheduler.py, write tolerates(tolerations, taint). Equal (the default) needs key and value; Exists needs only the key, and with no key matches every taint. A toleration with no effect matches every effect.

## Example edit

```python
if item.get("effect") and item["effect"] != taint["effect"]:
    continue
```

## Predict

> Which taints does {"operator": "Exists"} with no key tolerate?

## Check

```bash
forja test kubernetes-from-scratch --stage 11
```

Next: `forja stage kubernetes-from-scratch 12`
