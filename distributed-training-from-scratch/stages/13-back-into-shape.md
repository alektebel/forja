# Stage 13: Back into shape

**Edit:** `one.py` → `unflatten`

## Context

The vector has arrived, and the layers want their arrays back. The vector does not know where one ends. The shapes do.

## Your task

Undo flatten. `shapes` is a list of dicts like params, but with a shape in place of each array. Return a list of dicts of arrays.

## Example

```python
>>> unflatten(np.arange(5), [{"a": (2, 2)}, {"b": (1,)}])
[{'a': array([[0, 1],
       [2, 3]])}, {'b': array([4])}]
```

## Predict

> The vector is one number too short. Where will you see it?

## Check

```bash
forja test distributed-training-from-scratch --stage 13
```

Next: `forja stage distributed-training-from-scratch 14`
