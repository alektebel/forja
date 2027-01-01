# Stage 175: PPO's loss

**Edit:** `rlhf.py` → `ppo_loss`

## Context

The policy's part is stage 106's clipped objective. The critic learns too: its values should match the returns, A + V. Both are averaged over the answer tokens.

## Your task

Return c * (mean of (values - returns)^2 where the mask is 1) minus (mean of clipped(logp, old, advantage) where the mask is 1). Both means divide by mask.sum().

## Example

```python
>>> float(ppo_loss(Tensor(np.zeros((1, 2))), Tensor(np.ones((1, 2))), np.zeros((1, 2)), np.ones((1, 2)), np.zeros((1, 2)), np.ones((1, 2))).data)
-0.5
```

## Predict

> The values are 3 off at the start. What does c decide?

## Check

```bash
forja test llm-from-scratch --stage 175
```

Next: `forja stage llm-from-scratch 176`
