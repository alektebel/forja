# Stage 4: The order to create things in

**Edit:** `refs.py` → `order`

## Context

Nobody writes the order. It falls out of the graph: a resource is ready when everything it depends on is done.

## Your task

In refs.py, write order(config): every address once, dependencies first, taking the ready address that sorts first. Raise ValueError on a cycle.

## Example edit

```python
done.append(ready[0])
```

## Predict

> bucket.logs and network.main depend on nothing. Which comes first?

## Check

```bash
forja test terraform-from-scratch --stage 4
```

Next: `forja stage terraform-from-scratch 5`
