# Stage 27: Find the new ReplicaSet

**Edit:** `deployment.py` → `find_new_rs`

## Context

Before creating anything the controller looks for a ReplicaSet that already runs the current template. That is what makes a rollback reuse the old one.

## Your task

In deployment.py, write find_new_rs(deploy, rss): the ReplicaSet whose template equals the Deployment's once the pod-template-hash label is ignored, the oldest if several match, else None. Do not modify the ReplicaSets.

## Example edit

```python
tmpl = copy.deepcopy(rs["template"])
tmpl["labels"].pop(HASH_LABEL, None)
```

## Predict

> Why can't you compare the two templates with == directly?

## Check

```bash
forja test kubernetes-from-scratch --stage 27
```

Next: `forja stage kubernetes-from-scratch 28`
