# Stage 45: Remember keys and values

**Edit:** `generate.py` → `KVCache.append`

## Context

For each new token, the model reads the whole text again and computes the same keys and values as before. Store them.

## Your task

Add the new keys and values after the stored ones, joined along time with concat. The first time there is nothing stored yet. Return everything stored: keys, values (both Tensors).

## Example

```python
>>> cache.append(k, v)[0].shape[-2] == len(cache)
True
```

## Predict

> The cache holds 3 tokens and you append 2. How many keys come back?

## Check

```bash
forja test llm-from-scratch --stage 45
```

Next: `forja stage llm-from-scratch 46`
