# Stage 36: Start slowly

**Edit:** `train.py` → `warmup`

## Context

Training changes the weights in small steps. The first steps start from random weights and can go badly wrong, so begin with tiny ones.

## Your task

Return a rate that rises in a straight line, reaches lr at step number `steps`, and stays there. The first step is 1.

## Example

```python
>>> warmup(2, 0.8, 4)
0.4
```

## Predict

> With 4 warm-up steps, what fraction of lr does step 1 use?

## Check

```bash
forja test llm-from-scratch --stage 36
```

Next: `forja stage llm-from-scratch 37`
