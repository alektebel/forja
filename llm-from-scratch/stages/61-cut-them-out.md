# Stage 61: Cut them out

**Edit:** `copies.py` → `cut_repeats`

## Context

Lee and others removed every repeated piece of 50 tokens or more. After that, their models recited training text ten times less often.

## Your task

Return ids without every id that is in one of the repeated pieces.

## Example

```python
>>> cut_repeats([1, 2, 3, 9, 1, 2, 3], 3)
[1, 2, 3, 9]
```

## Predict

> Why 50 tokens and not 5?

## Check

```bash
forja test llm-from-scratch --stage 61
```

Next: `forja stage llm-from-scratch 62`
