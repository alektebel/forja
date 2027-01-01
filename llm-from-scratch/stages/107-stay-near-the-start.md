# Stage 107: Stay near the start

**Edit:** `reinforce.py` → `kl`

## Context

DeepSeekMath keeps the model near the reference with a KL term in the loss. It estimates KL per token as e^(ref - logp) - (ref - logp) - 1: never below 0, 0 when they agree.

## Your task

gap = ref - logp. Return exp(gap) - gap - 1.

## Example

```python
>>> kl(Tensor([-1.0]), np.array([-1.0])).data
array([0.])
```

## Predict

> Why not just logp - ref?

## Check

```bash
forja test llm-from-scratch --stage 107
```

Next: `forja stage llm-from-scratch 108`
