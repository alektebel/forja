# Stage 14: Push: tags move, digests do not

**Edit:** `artifact.py` → `push`

## Context

A registry stores content by digest and keeps tags as pointers. Pushing a tag again moves the pointer and leaves the old content where it was.

## Your task

In artifact.py, write push(registry, repo, tag, content): store the bytes under their digest, point (repo, tag) at it, return the digest.

## Example edit

```python
registry["tags"][(repo, tag)] = key
```

## Predict

> You push v1 twice with different content. What does the first digest point to now?

## Check

```bash
forja test cicd-from-scratch --stage 14
```

Next: `forja stage cicd-from-scratch 15`
