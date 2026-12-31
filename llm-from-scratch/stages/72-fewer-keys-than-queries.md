# Stage 72: Fewer keys than queries

**Edit:** `heads.py` → `repeat_heads`

## Context

Your model keeps keys and values for every head: 2 * C numbers per token and layer. GQA lets a group of query heads share one key head. Llama 3 and MiniCPM5 use 8 or 2 key heads for many more query heads.

## Your task

k has G key heads: (B, G, T, S). Return (B, heads, T, S), where query head h gets key head h // (heads // G). Index the Tensor, so that gradients flow back.

## Example

```python
>>> k = Tensor(np.arange(4.0).reshape(1, 2, 2, 1))
>>> repeat_heads(k, 4).data[0, :, 0, 0]
array([0., 0., 2., 2.])
```

## Predict

> Should the cache keep the repeated keys, or the G heads?

## Check

```bash
forja test llm-from-scratch --stage 72
```

Next: `forja stage llm-from-scratch 73`
