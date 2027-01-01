# Stage 120: One expert

**Edit:** `experts.py` → `expert`

## Context

An expert is your feedforward, with its own weights: w["up"] holds the up weights of all experts, (E, C, 2C).

## Your task

Return model.feedforward's formula with w["up"][e], w["gate"][e] and w["down"][e].

## Example

```python
>>> w = weights(Config(vocab=11, width=8, heads=2, layers=1), 3)["blocks"][0]
>>> expert(Tensor(np.ones((1, 2, 8))), w, 1).shape
(1, 2, 8)
```

## Predict

> Each expert here is as big as the dense feedforward. With 4 experts and k = 1, how do weights and work per token compare?

## Check

```bash
forja test llm-from-scratch --stage 120
```

Next: `forja stage llm-from-scratch 121`
