# Stage 124: A bias that only chooses

**Edit:** `experts.py` → `route`

## Context

DeepSeek V3 balances without that loss: each expert has a bias added to its score when choosing, and only then. The gates use the scores without it.

## Your task

logits = x @ w["router"]. Return (logits, top_k(logits.data + bias, k)).

## Example

```python
>>> w = weights(Config(vocab=11, width=8, heads=2, layers=1), 2)["blocks"][0]
>>> _, chosen = route(Tensor(np.ones((1, 1, 8))), w, 1, np.array([0.0, 99.0]))
>>> chosen.tolist()
[[[False, True]]]
```

## Predict

> Why keep the bias out of the gates?

## Check

```bash
forja test llm-from-scratch --stage 124
```

Next: `forja stage llm-from-scratch 125`
