# Stage 25: A vector for each token

**Edit:** `model.py` → `embed`

## Context

Each token gets a row of numbers that the model learns. From here on they are Tensors (engine.py): arrays that also find their gradient, which is how much, and which way, each number changes the final error.

## Your task

This is an embedding. Given a table (vocab, C) and ids (B, T), return the matching rows as a Tensor of shape (B, T, C). B is how many texts, T how many tokens in each, C how many numbers per token.

## Example

```python
>>> embed(table, np.array([[2, 0]])).shape
(1, 2, C)
```

## Predict

> 64 sentences of 10 tokens, 32 numbers each: what is the output shape?

## Check

```bash
forja test llm-from-scratch --stage 25
```

Next: `forja stage llm-from-scratch 26`
