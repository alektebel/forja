# Stage 26: Blue-green cutover

**Edit:** `rollout.py` → `cutover`

## Context

Blue-green keeps two full copies and moves the router. The old copy keeps running, which makes rollback a pointer change.

## Your task

In rollout.py, write cutover(state, action, healthy=True): on "switch" swap live and idle if the idle colour is healthy and remember the old live as previous; on "rollback" go back to previous. Return a new dict.

## Example edit

```python
return {"live": state["idle"], "idle": state["live"], "previous": state["live"]}
```

## Predict

> Why is a blue-green rollback faster than a rolling one?

## Check

```bash
forja test cicd-from-scratch --stage 26
```

Next: `forja stage cicd-from-scratch 27`
