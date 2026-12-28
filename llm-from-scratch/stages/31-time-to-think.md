# Stage 31: Time to think

**Edit:** `model.py` → `feedforward`

## Context

Attention moves information between tokens. This step works on each token alone, and one half decides how much of the other half gets through.

## Your task

Multiply x @ w['up'] by silu(x @ w['gate']), number by number, then multiply the result by the matrix w['down'].

## Example

```python
>>> feedforward(x, w).shape == x.shape
True
```

## Predict

> If you change token 3, does the output of token 5 change?

## Check

```bash
forja test llm-from-scratch --stage 31
```

Next: `forja stage llm-from-scratch 32`
