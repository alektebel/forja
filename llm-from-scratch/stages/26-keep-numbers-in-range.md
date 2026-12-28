# Stage 26: Keep numbers in range

**Edit:** `model.py` → `rmsnorm`

## Context

A model is many steps in a row, and numbers can grow or vanish on the way. Before each step, bring every token's vector back to a standard size.

## Your task

For each token compute sqrt(mean of squares + eps). Divide the vector by it and multiply by gain. eps is a tiny number that avoids 0 / 0, and gain is learned.

## Example

```python
>>> rmsnorm(Tensor([[[2.0, 2.0]]]), Tensor([1.0, 1.0])).data
array([[[0.99999988, 0.99999988]]])
```

## Predict

> One token is ten times another. How do they compare after the norm?

## Check

```bash
forja test llm-from-scratch --stage 26
```

Next: `forja stage llm-from-scratch 27`
