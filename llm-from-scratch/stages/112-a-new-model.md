# Stage 112: A new model

**Edit:** `whole.py` → `pretrain`

## Context

Pretraining from nothing, on those ids.

## Your task

params = init_params(cfg, seed); train(params, cfg, ids, steps, seed=seed); return params.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> sorted(pretrain(list(range(11)) * 8, cfg, 2))[:2]
['blocks', 'embed']
```

## Predict

> Plain attention, and not MLA or a window. Why, after stage 86?

## Check

```bash
forja test llm-from-scratch --stage 112
```

Next: `forja stage llm-from-scratch 113`
