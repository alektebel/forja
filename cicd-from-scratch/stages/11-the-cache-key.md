# Stage 11: The cache key

**Edit:** `cache.py` → `cache_key`

## Context

The key promises that the same key means the same output. It covers the command, the environment, the declared inputs and the keys of the jobs before it.

## Your task

In cache.py, write cache_key(job, files, dep_keys): the digest of the JSON body in the docstring, with sorted keys and compact separators.

## Example edit

```python
"inputs": tree_digest(select_inputs(files, job["inputs"]))
```

## Predict

> Someone edits README.md. Should the test job's key change?

## Check

```bash
forja test cicd-from-scratch --stage 11
```

Next: `forja stage cicd-from-scratch 12`
