# Stage 11: The cache key of a build step

**Edit:** `image.py` → `step_key`

## Context

RUN is cached on its text alone: Docker does not know what the command reads. COPY is cached on the content of the files it copies.

## Your task

In image.py, write step_key(parent_key, step, files): digest of parent key, newline, instruction, space, arguments; for COPY and ADD also a newline and the digest of the copied files' listing.

## Example edit

```python
if instruction in ("COPY", "ADD"):
```

## Predict

> You change main.py. Does the key of RUN pip install change?

## Check

```bash
forja test docker-from-scratch --stage 11
```

Next: `forja stage docker-from-scratch 12`
