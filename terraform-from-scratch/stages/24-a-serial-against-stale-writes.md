# Stage 24: A serial against stale writes

**Edit:** `statefile.py` → `save`

## Context

The lock stops overlap. The serial stops a run that read the state before someone else's apply from overwriting it afterwards.

## Your task

In statefile.py, write save(backend, state, serial): raise ValueError unless backend["serial"] equals serial; otherwise store a deep copy, increment the serial and return it.

## Example edit

```python
backend["state"] = copy.deepcopy(state)
```

## Predict

> You read serial 4, a colleague applies, you save. What should happen?

## Check

```bash
forja test terraform-from-scratch --stage 24
```

Next: `forja stage terraform-from-scratch 25`
