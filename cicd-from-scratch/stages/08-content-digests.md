# Stage 8: Content digests

**Edit:** `cache.py` → `digest`

## Context

Everything in a build system is named by the hash of its content. Two things with the same digest are the same thing, on any machine.

## Your task

In cache.py, write digest(data): "sha256:" followed by the hex sha256 of the bytes.

## Example edit

```python
return "sha256:" + hashlib.sha256(data).hexdigest()
```

## Predict

> Two runners build the same bytes at different times. Same digest?

## Check

```bash
forja test cicd-from-scratch --stage 8
```

Next: `forja stage cicd-from-scratch 9`
