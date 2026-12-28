# Stage 42: Test on new text

**Edit:** `train.py` → `evaluate`

## Context

A model can memorise its training text. Only text it has never seen shows whether it learned.

## Your task

Cut ids into windows of length tokens, side by side, keeping each full window that also has its answers. Return their loss as a float.

## Example

```python
>>> evaluate(params, cfg, val_ids, 48)
5.9...
```

## Predict

> With 9 ids and windows of 4, how many full windows have all their answers?

## Check

```bash
forja test llm-from-scratch --stage 42
```

Next: `forja stage llm-from-scratch 43`
