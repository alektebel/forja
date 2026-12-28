# Stage 16: What comes after what?

**Edit:** `bigram.py` → `count_next`

## Context

The smallest language model there is: for each token, count which tokens followed it.

## Your task

Return a vocab x vocab table of ints where table[a][b] is how often b came right after a.

## Example

```python
>>> count_next([0, 1, 0, 1], 2)
[[0, 2], [1, 0]]
```

## Predict

> In [0, 1, 0, 1, 2], which token never has anything after it?

## Check

```bash
forja test llm-from-scratch --stage 16
```

Next: `forja stage llm-from-scratch 17`
