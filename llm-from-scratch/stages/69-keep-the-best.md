# Stage 69: Keep the best

**Edit:** `judge.py` → `best`

## Context

DCLM kept the best 10% by the grade of its judge, and found that 10% beat 15% and 20%. A fixed share does not depend on what the numbers of the judge mean.

## Your task

Return the things with the best grades: int(len(things) * share) of them, in their old order. Equal grades: the earlier thing first.

## Example

```python
>>> best(["a", "b", "c", "d"], [0.1, 0.9, 0.5, 0.9], 0.5)
['b', 'd']
```

## Predict

> Why not keep every page with a grade over 0.5?

## Check

```bash
forja test llm-from-scratch --stage 69
```

Next: `forja stage llm-from-scratch 70`
