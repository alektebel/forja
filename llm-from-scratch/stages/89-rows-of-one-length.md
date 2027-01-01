# Stage 89: Rows of one length

**Edit:** `tune.py` → `pad`

## Context

A batch is one array, but the rows are not equally long. Fill the short ones with 0 at the end. The mask is 0 there, so the filler is never graded.

## Your task

rows is a list of (inputs, targets, mask). Return three int arrays (B, T), where T is the longest row, each row filled with 0 at the end.

## Example

```python
>>> x, y, m = pad([([1, 2], [2, 3], [0, 1]), ([5], [6], [1])])
>>> m.tolist()
[[0, 1], [1, 0]]
```

## Predict

> The padding is 0, a real token id. Why does that not matter?

## Check

```bash
forja test llm-from-scratch --stage 89
```

Next: `forja stage llm-from-scratch 90`
