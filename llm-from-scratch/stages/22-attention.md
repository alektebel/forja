# Stage 22: Attention

**Edit:** `attention.py` → `attention`

## Context

This is the operation that transformers are built on. You have all four parts.

## Your task

Return one output row per query: score against all keys, mask the future, softmax each row, mix the values.

## Example

```python
>>> attention([[1.0]], [[1.0]], [[7.0]])
[[7.0]]
```

## Predict

> Whatever the keys are, what does the first token get back?

## Check

```bash
forja test llm-from-scratch --stage 22
```

Next: `forja stage llm-from-scratch 23`
