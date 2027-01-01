# Stage 118: Pick the experts

**Edit:** `experts.py` → `top_k`

## Context

The router gives each token a score for each expert. Each token goes to its k best.

## Your task

scores is an array (B, T, E). Return a bool array of the same shape, True at each token's k best. On a tie, the first.

## Example

```python
>>> top_k(np.array([[[0.1, 0.9, 0.5]]]), 2).tolist()
[[[False, True, True]]]
```

## Predict

> With k = E, what is left of MoE?

## Check

```bash
forja test llm-from-scratch --stage 118
```

Next: `forja stage llm-from-scratch 119`
