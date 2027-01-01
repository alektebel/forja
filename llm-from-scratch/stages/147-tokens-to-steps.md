# Stage 147: Tokens to steps

**Edit:** `scaling.py` → `steps_for`

## Context

train() sees `size` windows of `context` tokens per step.

## Your task

Return max(1, round(tokens / (size * context))).

## Example

```python
>>> steps_for(3840), steps_for(10)
(10, 1)
```

## Predict

> A model of width 64 with a budget of 3e9 gets 6 steps. What will its loss say about its size?

## Check

```bash
forja test llm-from-scratch --stage 147
```

Next: `forja stage llm-from-scratch 148`
