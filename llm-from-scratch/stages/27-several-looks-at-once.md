# Stage 27: Several looks at once

**Edit:** `model.py` → `split_heads`

## Context

One attention can look for one thing. So we cut each vector into equal pieces, called heads, and each one looks for something different.

## Your task

Turn (B, T, C) into (B, heads, T, C / heads). Head 0 gets the first C / heads numbers of every token.

## Example

```python
>>> split_heads(x, 2).shape      # x is (1, 3, 4)
(1, 2, 3, 2)
```

## Predict

> A token is [0, 1, 2, 3] and there are 2 heads. Which numbers go to head 1?

## Check

```bash
forja test llm-from-scratch --stage 27
```

Next: `forja stage llm-from-scratch 28`
