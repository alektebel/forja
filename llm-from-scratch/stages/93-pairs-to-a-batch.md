# Stage 93: Pairs to a batch

**Edit:** `tune.py` → `batch_of`

## Context

Now put the three together: each pair joined, shifted, and all of them padded.

## Your task

pairs is a list of (prompt ids, answer ids). Return pad of shift(*join(prompt, answer)) for each pair.

## Example

```python
>>> x, y, m = batch_of([([1, 2], [3])])
>>> x.tolist(), y.tolist(), m.tolist()
([[1, 2]], [[2, 3]], [[0, 1]])
```

## Predict

> Where in x is the last answer token?

## Check

```bash
forja test llm-from-scratch --stage 93
```

Next: `forja stage llm-from-scratch 94`
