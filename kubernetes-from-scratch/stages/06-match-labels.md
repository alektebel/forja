# Stage 6: Match labels

**Edit:** `labels.py` → `match_labels`

## Context

Nothing in Kubernetes refers to a pod by name. A Service or a ReplicaSet carries a set of labels, and the pods that have them are its pods.

## Your task

In labels.py, write match_labels(want, labels): True when every key in want is present in labels with the same value. An empty want matches everything.

## Example edit

```python
return all(key in labels and labels[key] == value for key, value in want.items())
```

## Predict

> Does {"app": "web"} match a pod labelled app=web, env=prod?

## Check

```bash
forja test kubernetes-from-scratch --stage 6
```

Next: `forja stage kubernetes-from-scratch 7`
