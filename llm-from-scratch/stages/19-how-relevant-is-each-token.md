# Stage 19: How relevant is each token?

**Edit:** `attention.py` → `scores`

## Context

The bigram model sees one token. Attention lets a token look at others. Each token has a key, a list of numbers that says what it offers, and a query, one that says what it looks for.

## Your task

Return one score per key: multiply query and key place by place, add it all up (the dot product), and divide by the square root of how many numbers the query has.

## Example

```python
>>> scores([1.0, 0.0, 0.0, 0.0], [[6.0, 0.0, 0.0, 0.0]])
[3.0]
```

## Predict

> The dot product is 4 and the vectors have 4 numbers. What is the score?

## Check

```bash
forja test llm-from-scratch --stage 19
```

Next: `forja stage llm-from-scratch 20`
