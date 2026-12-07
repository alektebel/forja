# Stage 18: The next version from the commits

**Edit:** `artifact.py` → `next_version`

## Context

Conventional commits let the pipeline choose the version number: a fix is a patch, a feature is a minor, a breaking change is a major.

## Your task

In artifact.py, write next_version(version, commits): apply the largest bump once. feat is minor; fix and perf are patch; ! before the colon or a line starting BREAKING CHANGE: is major; anything else is no release.

## Example edit

```python
kind = head.partition("(")[0]
```

## Predict

> Commits: fix, feat, fix on 1.4.2. What is the next version?

## Check

```bash
forja test cicd-from-scratch --stage 18
```

Next: `forja stage cicd-from-scratch 19`
