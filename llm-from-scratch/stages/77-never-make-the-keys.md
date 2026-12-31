# Stage 77: Never make the keys

**Edit:** `heads.py` → `absorb`

## Context

When it writes, MLA does not make keys from the latent at all. q . (c @ U) is (q @ U.T) . c: turn the query into the space of the latent once, and score it against the cache directly.

## Your task

q: (B, H, T, S), arrays. up_key: (L, H * S), head h has columns h * S to h * S + S. Return (B, H, T, L): each head's q times the transpose of its part of up_key.

## Example

```python
>>> absorb(np.ones((1, 2, 1, 3)), np.ones((4, 6)), 2).shape
(1, 2, 1, 4)
```

## Predict

> Why does this trick not work for the turned part?

## Check

```bash
forja test llm-from-scratch --stage 77
```

Next: `forja stage llm-from-scratch 78`
