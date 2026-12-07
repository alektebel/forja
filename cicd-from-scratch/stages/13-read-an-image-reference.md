# Stage 13: Read an image reference

**Edit:** `artifact.py` → `parse_ref`

## Context

app:1.2, app@sha256:..., localhost:5000/app. One string holds a repository, maybe a tag, maybe a digest, and a colon that is sometimes a port.

## Your task

In artifact.py, write parse_ref(ref): (repository, tag, digest). No tag and no digest means the tag latest. Only a colon after the last slash starts a tag. Empty repository: ValueError.

## Example edit

```python
last = name.rsplit("/", 1)[-1]
```

## Predict

> What is the tag in localhost:5000/app?

## Check

```bash
forja test cicd-from-scratch --stage 13
```

Next: `forja stage cicd-from-scratch 14`
