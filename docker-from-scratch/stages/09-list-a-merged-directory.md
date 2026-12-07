# Stage 9: List a merged directory

**Edit:** `overlay.py` → `listdir`

## Context

ls inside a container shows one directory that is really several stacked ones, minus whatever the container deleted.

## Your task

In overlay.py, write listdir(mount, directory): the sorted names directly inside it ("" is the root), merging all lowers and the upper directory and leaving out paths marked deleted.

## Example edit

```python
names.add(path[len(prefix):].split("/", 1)[0])
```

## Predict

> Every file in tmp/ was deleted in the container. Does tmp still show up?

## Check

```bash
forja test docker-from-scratch --stage 9
```

Next: `forja stage docker-from-scratch 10`
