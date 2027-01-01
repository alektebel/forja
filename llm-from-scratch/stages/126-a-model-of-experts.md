# Stage 126: A model of experts

**Edit:** `experts.py` → `moe_forward`

## Context

Now the whole model, with a mixture in place of each feedforward. seen collects each layer's routing, for the balance loss and the nudges.

## Your task

As model.forward, but each block: x = x + self_attention(rmsnorm(x, norm1), w, heads); h = rmsnorm(x, norm2); logits, chosen = route(h, w, k, that layer's bias); seen.append((logits, chosen)); x = x + mixture(h, w, gates(logits, chosen)).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); seen = []
>>> moe_forward(weights(cfg, 2), cfg, np.array([[1, 2]]), 1, [np.zeros(2)], seen).shape, len(seen)
((1, 2, 11), 1)
```

## Predict

> 4 experts, k = 1: four times the feedforward weights, the same work per token. Will it beat the dense model?

## Check

```bash
forja test llm-from-scratch --stage 126
```

Next: `forja stage llm-from-scratch 127`
