# Stage 22: Lock the state

**Edit:** `statefile.py` → `lock`

## Context

Two applies at once each create resources the other's state never hears of. A lock makes the second one wait, and tells it who to ask.

## Your task

In statefile.py, write lock(backend, who): set backend["lock"] when it is None; otherwise raise ValueError naming the holder, even if the holder is the same person.

## Example edit

```python
if backend["lock"] is not None:
    raise ValueError("state is locked by %s" % backend["lock"])
```

## Predict

> Your CI job and you both run apply. What should the second one see?

## Check

```bash
forja test terraform-from-scratch --stage 22
```

Next: `forja stage terraform-from-scratch 23`
