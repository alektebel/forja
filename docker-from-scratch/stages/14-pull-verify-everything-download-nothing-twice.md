# Stage 14: Pull: verify everything, download nothing twice

**Edit:** `image.py` → `pull`

## Context

Because every blob is named by its digest, the client can skip what it already has and can prove that what it received is what it asked for.

## Your task

In image.py, write pull(registry, ref, store): fetch manifest, config and layers in order, skipping digests already in the store, refusing any blob whose digest or size is wrong, and return the digests fetched.

## Example edit

```python
if digest(blob) != name or (size is not None and len(blob) != size):
    raise ValueError(...)
```

## Predict

> You pull a second image built on the same base. What is downloaded?

## Check

```bash
forja test docker-from-scratch --stage 14
```

Next: `forja stage docker-from-scratch 15`
