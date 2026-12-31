# Stage 75: Keep a summary

**Edit:** `heads.py` → `latent`

## Context

MLA (DeepSeek V2 and V3) keeps a small latent for each token, from which each head makes its own keys and values. Rope cannot go through it, so a small turned key, shared by all heads, travels beside it.

## Your task

Return two Tensors: rmsnorm(x @ w["compress"], w["latent_norm"]), shape (B, T, L), and rope of x @ w["key_turn"] as one head: (B, 1, T, R).

## Example

```python
>>> w = weights(Config(vocab=11), "mla")["blocks"][0]
>>> [t.shape for t in latent(Tensor(np.ones((1, 3, 32))), w)]
[(1, 3, 8), (1, 1, 3, 4)]
```

## Predict

> DeepSeek V3 keeps 512 + 64 numbers per token and layer. MHA with 128 heads of 128 would keep how many?

## Check

```bash
forja test llm-from-scratch --stage 75
```

Next: `forja stage llm-from-scratch 76`
