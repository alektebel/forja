# Stage 136: Was stopping worth it?

**Edit:** `looped.py` → `early_loss`

## Context

What early exit costs in loss, and what it saves in passes.

## Your task

where = exits(confidence(all_logits), threshold). Each token's logits from its pass. Return (cross-entropy on y, mean of where + 1). all_logits is (P, B, T, V).

## Example

```python
>>> early_loss(np.zeros((2, 1, 1, 4)), np.array([[0]]), 0.0)[1]
1.0
```

## Predict

> It uses 1.4 passes of 2 and its loss barely moves. What does the early pass already know?

## Check

```bash
forja test llm-from-scratch --stage 136
```

Next: `forja stage llm-from-scratch 137`
