# Stage 141: Tables are added

**Edit:** `positions.py` → `placed`

## Context

The learned table and the waves are added to the token vectors, once, before the first block.

## Your task

For "learned": x + params["pos"][:T]. For "sinusoid": x + sinusoid(T, C). Otherwise x as it is.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = weights(cfg)
>>> float(placed(p, Tensor(np.zeros((1, 2, 8))), "none").data.sum())
0.0
```

## Predict

> params["pos"] has cfg.context rows. What does the learned model do with a longer text?

## Check

```bash
forja test llm-from-scratch --stage 141
```

Next: `forja stage llm-from-scratch 142`
