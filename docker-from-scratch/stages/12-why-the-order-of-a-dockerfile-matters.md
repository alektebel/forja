# Stage 12: Why the order of a Dockerfile matters

**Edit:** `image.py` → `build_plan`

## Context

Each key includes its parent's key, so the first step that misses takes every later step with it. That is the whole reason to copy the dependency list before the code.

## Your task

In image.py, write build_plan(steps, files, cache): [("CACHED" | "BUILD", key)]. Chain the keys from ""; a step is CACHED only while every earlier step was.

## Example edit

```python
hit = hit and key in cache
```

## Predict

> COPY . /app comes before RUN pip install. What does a one-line code change cost?

## Check

```bash
forja test docker-from-scratch --stage 12
```

Next: `forja stage docker-from-scratch 13`
