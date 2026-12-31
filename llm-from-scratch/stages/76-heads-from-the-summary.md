# Stage 76: Heads from the summary

**Edit:** `heads.py` → `latent_attention`

## Context

Each head makes its keys and values from the latent. Its score adds two parts: query . key from the latent, and turned query . the shared turned key.

## Your task

Queries: split_heads(x @ w["query"]). Turned queries: rope(split_heads(x @ w["query_turn"])). Keys and values: split_heads(latent @ w["up_key"] / ["up_value"]). Scores: both parts, divided by sqrt(S + R). Mask, softmax, @ v, merge, @ w["out"].

## Example

```python
>>> w = weights(Config(vocab=11), "mla")["blocks"][0]
>>> latent_attention(Tensor(np.ones((1, 3, 32))), w, 4).shape
(1, 3, 32)
```

## Predict

> Adding the two scores is the same as joining q with q_turned and k with turned. Why?

## Check

```bash
forja test llm-from-scratch --stage 76
```

Next: `forja stage llm-from-scratch 77`
