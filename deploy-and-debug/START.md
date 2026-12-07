# Deploy & Debug

Capacity math, percentiles, SLOs and error budgets, root-causing injected faults from metrics, and safe rollout.

**41 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke deploy-and-debug
```

## Your first stage

Every token a model is holding costs memory in every layer: one K and one V tensor. With grouped-query attention the KV heads are fewer than the query heads.

In capacity.py, write kv_bytes_per_token: 2 x layers x KV heads x head_dim x dtype_bytes.

```python
return 2 * num_layers * num_kv_heads * head_dim * dtype_bytes
```

Predict: Bytes per token for Llama-3-8B: 32 layers, 8 KV heads, head_dim 128, fp16.

```bash
forja guide deploy-and-debug 1
forja test deploy-and-debug --stage 1
```
