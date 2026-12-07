# Stage 17: Promote what was tested

**Edit:** `artifact.py` → `promote`

## Context

Production should run the bytes staging verified. Promotion copies the digest between environments and never looks the tag up again.

## Your task

In artifact.py, write promote(envs, source, target): a copy of envs where the target has the source's ref and digest, verified False. Source not deployed or not verified: ValueError.

## Example edit

```python
result[target] = {"ref": envs[source]["ref"], "digest": envs[source]["digest"],
                  "verified": False}
```

## Predict

> Staging tested a build, then someone pushed the tag again. What goes to prod?

## Check

```bash
forja test cicd-from-scratch --stage 17
```

Next: `forja stage cicd-from-scratch 18`
