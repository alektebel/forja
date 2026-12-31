# Stage 73: One function for MHA, GQA and MQA

**Edit:** `heads.py` → `grouped_attention`

## Context

With as many key heads as query heads it is MHA, with one it is MQA (Shazeer, 2019), in between GQA (Ainslie, 2023). The weights say which: w["key"] has columns for G heads of size C / heads.

## Your task

Like self_attention: queries with `heads` heads, keys and values with G heads, repeated to `heads`. Rope on queries and keys, attend, merge, @ w["out"].

## Example

```python
>>> w = weights(Config(vocab=11), "mqa")["blocks"][0]
>>> grouped_attention(Tensor(np.ones((1, 3, 32))), w, 4).shape
(1, 3, 32)
```

## Predict

> With 1 key head, the cache is how many times smaller than with 4?

## Check

```bash
forja test llm-from-scratch --stage 73
```

Next: `forja stage llm-from-scratch 74`
