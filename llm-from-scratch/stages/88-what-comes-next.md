# Stage 88: What comes next

**Edit:** `tune.py` → `shift`

## Context

The model predicts each token from the ones before it. So the inputs lose the last token, the targets lose the first, and the mask goes with the targets.

## Your task

Return (ids[:-1], ids[1:], mask[1:]).

## Example

```python
>>> shift([5, 6, 7, 8], [0, 0, 1, 1])
([5, 6, 7], [6, 7, 8], [0, 1, 1])
```

## Predict

> Which input predicts the first answer token?

## Check

```bash
forja test llm-from-scratch --stage 88
```

Next: `forja stage llm-from-scratch 89`
