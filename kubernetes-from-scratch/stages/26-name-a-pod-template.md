# Stage 26: Name a pod template

**Edit:** `deployment.py` → `template_hash`

## Context

A Deployment makes one ReplicaSet per version of its pod template. The version is a hash of the template, so the same template always finds the same ReplicaSet.

## Your task

In deployment.py, write template_hash(template): the first 10 hex digits of sha256 over json.dumps(template, sort_keys=True, separators=(",", ":")).

## Example edit

```python
text = json.dumps(template, sort_keys=True, separators=(",", ":"))
```

## Predict

> You change only the replica count. Is that a new template?

## Check

```bash
forja test kubernetes-from-scratch --stage 26
```

Next: `forja stage kubernetes-from-scratch 27`
