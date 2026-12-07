# Stage 15: Resolve a reference

**Edit:** `artifact.py` → `resolve`

## Context

Resolving turns a name into the content it means at this moment. A reference that already carries a digest means the same thing forever.

## Your task

In artifact.py, write resolve(registry, ref): the digest. A written digest wins over the tag. Unknown tag or missing blob: LookupError.

## Example edit

```python
pinned = registry["tags"][(repo, tag)]
```

## Predict

> app:latest@sha256:abc — which one decides, the tag or the digest?

## Check

```bash
forja test cicd-from-scratch --stage 15
```

Next: `forja stage cicd-from-scratch 16`
