# Stage 21: Which pods are mine?

**Edit:** `replicaset.py` → `claim`

## Context

Labels say which pods a controller may take. The owner reference says which it has taken. Without the second, two controllers would delete each other's pods.

## Your task

In replicaset.py, write claim(rs, pods): pods owned by this ReplicaSet that still match its selector, plus matching pods with no owner that are in its namespace and not deleting. Sorted by name.

## Example edit

```python
if item["owner"] == rs["uid"]:
    mine.append(item)
elif item["owner"] is None and not item["deleting"]:
    mine.append(item)
```

## Predict

> You relabel one pod to debug it. What does the ReplicaSet do?

## Check

```bash
forja test kubernetes-from-scratch --stage 21
```

Next: `forja stage kubernetes-from-scratch 22`
