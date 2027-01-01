# Stage 173: A reward per token

**Edit:** `rlhf.py` → `token_rewards`

## Context

PPO learns per token. The reward model speaks once, at the end. InstructGPT also charges each token for drifting from the SFT model: -beta * (log pi - log pi_ref).

## Your task

Return a (B, T) array: -beta * (old - ref) where the mask is 1, 0 elsewhere, and score[i] added at the last position where row i's mask is 1.

## Example

```python
>>> token_rewards(np.array([1.0]), np.zeros((1, 3)), np.array([[0.0, -1.0, 0.0]]), np.array([[0, 1, 1]]))[0, 1:].tolist()
[-0.1, 1.0]
```

## Predict

> Why pay for the KL token by token, and not only in the loss, as GRPO does?

## Check

```bash
forja test llm-from-scratch --stage 173
```

Next: `forja stage llm-from-scratch 174`
