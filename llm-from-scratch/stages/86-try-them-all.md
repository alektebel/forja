# Stage 86: Try them all

**Edit:** `heads.py` → `forward_with`

## Context

To compare the heads, the model must use them. This is model.forward, but with any attention. `python3 llm.py` then trains a model with each, the same steps, and shows loss and cache.

## Your task

Like model.forward, but each block calls attention(y, w, cfg.heads) with its own weights w.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); params = weights(cfg, "mha")
>>> forward_with(params, cfg, np.array([[1, 2]]), self_attention).shape
(1, 2, 11)
```

## Predict

> Which one will lose most: GQA with 2 key heads, or a window of 8 tokens? Why?

## Check

```bash
forja test llm-from-scratch --stage 86
```

Next: `forja stage llm-from-scratch 87`
