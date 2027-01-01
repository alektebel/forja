# Stage 170: One number per position

**Edit:** `rlhf.py` → `head_scores`

## Context

For a reward or a value, the model must say a number, not a token. Add a head: a (C, 1) matrix after the last norm. with_head gives a copy of the model with model["head"].

## Your task

Return a (B, T) Tensor: hidden(model, cfg, ids) from ahead.py, normalised with rmsnorm and model["norm"], then @ model["head"], reshaped to the shape of ids.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> head_scores(with_head(init_params(cfg)), cfg, np.array([[1, 2, 3]])).shape
(1, 3)
```

## Predict

> The head reads the same vector the output scores read. What does it start from after SFT?

## Check

```bash
forja test llm-from-scratch --stage 170
```

Next: `forja stage llm-from-scratch 171`
