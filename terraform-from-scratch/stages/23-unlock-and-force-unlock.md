# Stage 23: Unlock, and force-unlock

**Edit:** `statefile.py` → `unlock`

## Context

A run that crashes leaves its lock behind. force-unlock exists for that, and for nothing else.

## Your task

In statefile.py, write unlock(backend, who, force=False): only the holder may release, unless force is True. Raise ValueError otherwise, and when nothing is locked.

## Example edit

```python
if backend["lock"] != who and not force:
```

## Predict

> Why is force-unlock dangerous while the other run is still alive?

## Check

```bash
forja test terraform-from-scratch --stage 23
```

Next: `forja stage terraform-from-scratch 24`
