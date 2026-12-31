# Stage 48: Fast generation

**Edit:** `generate.py` → `generate_cached`

## Context

The last stage: the same text as before, for a fraction of the work. Real LLM services do this.

## Your task

Read the prompt once, then feed the model only the token it has just written. The last one need not be read. Return the prompt plus n new tokens. Raise ValueError if they do not fit in cfg.context.

## Example

```python
>>> generate_cached(params, cfg, [1, 2, 3], 2, greedy)
[1, 2, 3, ..., ...]
```

## Predict

> A 3-token prompt and 37 new tokens. How many tokens must the model read in total?

## Check

```bash
forja test llm-from-scratch --stage 48
```

Next: `forja stage llm-from-scratch 49`
