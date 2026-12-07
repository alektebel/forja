# Stage 10: Read a Dockerfile

**Edit:** `image.py` → `parse_dockerfile`

## Context

A Dockerfile is a list of instructions, one layer each. Comments, blank lines and backslash continuations have to go before anything can be cached.

## Your task

In image.py, write parse_dockerfile(text): [(INSTRUCTION, arguments)]. Skip blank lines and lines starting with #, join lines ending in a backslash with one space, upper-case the instruction.

## Example edit

```python
word, _, rest = (pending + line).strip().partition(" ")
```

## Predict

> Is the # in RUN echo '# hi' a comment?

## Check

```bash
forja test docker-from-scratch --stage 10
```

Next: `forja stage docker-from-scratch 11`
