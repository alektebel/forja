# Stage 4: Chain IDs

**Edit:** `layers.py` → `chain_ids`

## Context

On disk a layer is stored together with everything below it. Its name there is the chain ID, so the same layer on a different base is a different directory.

## Your task

In layers.py, write chain_ids(diff_ids): the first is the first digest; each next one is digest(previous chain ID + " " + this digest) as UTF-8.

## Example edit

```python
digest(("%s %s" % (result[-1], item)).encode("utf-8"))
```

## Predict

> Two images use the same top layer on different bases. Can they share it on disk?

## Check

```bash
forja test docker-from-scratch --stage 4
```

Next: `forja stage docker-from-scratch 5`
