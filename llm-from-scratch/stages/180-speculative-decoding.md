# Stage 180: Speculative decoding

**Edit:** `speculate.py` → `speculative`

## Context

Put it together. With greedy choices the text must be exactly what the big model writes alone: the draft only changes how many calls it takes.

## Your task

ValueError if len(ids) + n + k > cfg.context. Else, until n tokens are added: draft k, verify, accept, count a call. Return (ids + exactly n new tokens, the calls of the big model).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1, context=20); p = init_params(cfg)
>>> speculative(p, cfg, p, cfg, [1], 8, 3)[1]
2
```

## Predict

> The draft agrees half the time, k = 4. About how many tokens per call?

## Check

```bash
forja test llm-from-scratch --stage 180
```

You finished the course.
