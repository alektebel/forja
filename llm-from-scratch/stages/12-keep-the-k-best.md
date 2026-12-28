# Stage 12: Keep the k best

**Edit:** `sampling.py` → `top_k`

## Context

Thousands of unlikely tokens add up to a real chance of nonsense. Cut the list.

## Your task

Return a new list with the k largest scores in their places and the rest set to DROPPED. On a tie, smaller indexes stay.

## Example

```python
>>> top_k([1.0, 4.0, 3.0], 2)
[-inf, 4.0, 3.0]
```

## Predict

> Three scores are all 5.0 and k is 2. How many stay?

## Check

```bash
forja test llm-from-scratch --stage 12
```

Next: `forja stage llm-from-scratch 13`
