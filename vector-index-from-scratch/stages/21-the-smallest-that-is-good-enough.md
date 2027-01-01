# Stage 21: The smallest that is good enough

**Edit:** `tune.py` → `smallest_setting`

## Context

Choose a setting: the smallest one that reaches the target recall. More only costs work.

## Your task

rows are frontier rows, in any order. Return the smallest setting whose recall is at least target. If none is, raise ValueError.

## Example

```python
>>> smallest_setting([{'setting': 3, 'recall': 0.9}, {'setting': 1, 'recall': 0.5}], 0.8)
3
```

## Predict

> No setting reaches the target. Why not return the largest?

## Check

```bash
forja test vector-index-from-scratch --stage 21
```

Next: `forja stage vector-index-from-scratch 22`
