# Stage 135: When to stop

**Edit:** `looped.py` → `exits`

## Context

Each token leaves at the first pass where it is sure enough. If it never is, it uses the last pass.

## Your task

confidences is (P, B, T). Return (B, T): the first pass with confidence >= threshold, or P - 1. Do not change the input.

## Example

```python
>>> exits(np.array([[[0.2, 0.9]], [[0.8, 0.1]]]), 0.5).tolist()
[[1, 0]]
```

## Predict

> A token sure at pass 0 and unsure at pass 1: which does it use?

## Check

```bash
forja test llm-from-scratch --stage 135
```

Next: `forja stage llm-from-scratch 136`
