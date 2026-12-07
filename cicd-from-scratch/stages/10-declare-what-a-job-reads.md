# Stage 10: Declare what a job reads

**Edit:** `cache.py` → `select_inputs`

## Context

A cache is only as good as the list of inputs. Declare too few and a change is missed; declare everything and nothing is ever cached.

## Your task

In cache.py, write select_inputs(files, patterns): the {path: bytes} entries whose path matches any pattern with fnmatch.fnmatchcase.

## Example edit

```python
if any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)
```

## Predict

> Does the pattern src/* match src/a/b.py?

## Check

```bash
forja test cicd-from-scratch --stage 10
```

Next: `forja stage cicd-from-scratch 11`
