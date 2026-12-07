# Stage 28: Rename without destroying

**Edit:** `statefile.py` → `move`

## Context

Rename a block in the file and the plan shows one destroy and one create. Moving the state entry tells the tool it is the same resource.

## Your task

In statefile.py, write move(state, old, new): move the entry and rewrite every deps list that named the old address, keeping it sorted. ValueError if old is missing or new exists.

## Example edit

```python
state[new] = state.pop(old)
```

## Predict

> You rename subnet.app to subnet.backend in the file only. What does plan show?

## Check

```bash
forja test terraform-from-scratch --stage 28
```

Next: `forja stage terraform-from-scratch 29`
