# Stage 67: Learn from all pages

**Edit:** `judge.py` → `study`

## Context

One pass over the graded pages is not enough. Go over them again and again, in the same order.

## Your task

Make empty weights. Make the features of each text once. Then `rounds` times, nudge with every (features, good) pair in order. Return the weights.

## Example

```python
>>> weights = study([("a good day", 1), ("lol", 0)])
>>> weights["good"] > 0 > weights["lol"]
True
```

## Predict

> The judge read only 80 pages. What can it learn that you did not want?

## Check

```bash
forja test llm-from-scratch --stage 67
```

Next: `forja stage llm-from-scratch 68`
