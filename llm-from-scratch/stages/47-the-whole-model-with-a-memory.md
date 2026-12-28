# Stage 47: The whole model with a memory

**Edit:** `generate.py` → `cached_logits`

## Context

Each layer has its own keys and values, so each layer needs its own cache.

## Your task

Embed new_ids, run every block using cached_attention with that layer's cache, then finish like forward. Return the last position's scores as a list of floats.

## Example

```python
>>> cached_logits(params, cfg, [4], caches)
[0.1..., ...]
```

## Predict

> A model with 2 layers reads a 5-token prompt. How many keys are stored in total, per head?

## Check

```bash
forja test llm-from-scratch --stage 47
```

Next: `forja stage llm-from-scratch 48`
