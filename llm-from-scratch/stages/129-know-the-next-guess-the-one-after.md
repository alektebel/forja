# Stage 129: Know the next, guess the one after

**Edit:** `ahead.py` → `look_ahead`

## Context

DeepSeek's MTP block reads the hidden state at t and the embedding of token t + 1, each normalised and projected, added, then one transformer block.

## Your task

w = params["ahead"][0]. Return block of rmsnorm(h, w["norm_h"]) @ w["from_hidden"] + rmsnorm(embed(params["embed"], next_ids), w["norm_t"]) @ w["from_token"], with self_attention.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = weights(cfg)
>>> look_ahead(p, cfg, Tensor(np.ones((1, 2, 8))), np.array([[3, 4]])).shape
(1, 2, 8)
```

## Predict

> In training, next_ids are the true tokens. When writing, whose are they?

## Check

```bash
forja test llm-from-scratch --stage 129
```

Next: `forja stage llm-from-scratch 130`
