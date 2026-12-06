# Stage 22: Masked scaled dot-product attention

**Edit:** `dit.py` → `attention`

## Context

Every mask in the next module plugs in here. A masked key gets no weight, and a query with no visible key is a bug, not a NaN to propagate.

## Your task

In dit.py, write attention(q, k, v, mask): softmax of q.k / sqrt(d) over allowed keys (subtract the max first), weighted sum of values. Raise ValueError if a query sees nothing.

## Example edit

```python
logits = [dot(qi, k[j]) / math.sqrt(d) for j in allowed]
top = max(logits)
weights = [math.exp(s - top) for s in logits]
```

## Predict

> Why subtract the largest logit before exp?

## Check

```bash
forja test video-world-model-from-scratch --stage 22
```

Next: `forja stage video-world-model-from-scratch 23`
