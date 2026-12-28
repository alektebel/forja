# Stage 46: Attend with a memory

**Edit:** `generate.py` → `cached_attention`

## Context

Now attention can receive only the new tokens and still look at all the old ones.

## Your task

Do what self_attention does, but rotate the new queries and keys starting at the position after the last cached token. Store the rotated keys and the values, and attend to everything the cache returns.

## Example

```python
>>> cached_attention(new_token, w, 2, cache).shape
(1, 1, C)
```

## Predict

> The cache holds 7 tokens. What is the position of the next one?

## Check

```bash
forja test llm-from-scratch --stage 46
```

Next: `forja stage llm-from-scratch 47`
