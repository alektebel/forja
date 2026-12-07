# Stage 1: KV cache bytes per token

**Edit:** `capacity.py` → `kv_bytes_per_token`

## Context

Every token a model is holding costs memory in every layer: one K and one V tensor. With grouped-query attention the KV heads are fewer than the query heads.

## Your task

In capacity.py, write kv_bytes_per_token: 2 x layers x KV heads x head_dim x dtype_bytes.

## Example edit

```python
return 2 * num_layers * num_kv_heads * head_dim * dtype_bytes
```

## Predict

> Bytes per token for Llama-3-8B: 32 layers, 8 KV heads, head_dim 128, fp16.

## Check

```bash
forja test deploy-and-debug --stage 1
```

Next: `forja stage deploy-and-debug 2`
