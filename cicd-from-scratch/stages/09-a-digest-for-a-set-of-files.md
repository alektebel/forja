# Stage 9: A digest for a set of files

**Edit:** `cache.py` → `tree_digest`

## Context

A job reads many files. One digest for the set has to change when any content or any path changes, and must not depend on the order the files were listed.

## Your task

In cache.py, write tree_digest(files): digest of the lines path + NUL + digest(content) + newline, over the paths in sorted order.

## Example edit

```python
"%s\0%s\n" % (path, digest(files[path]))
```

## Predict

> You rename a file without changing it. Does the tree digest change?

## Check

```bash
forja test cicd-from-scratch --stage 9
```

Next: `forja stage cicd-from-scratch 10`
