# Stage 174: Advantages from a critic

**Edit:** `rlhf.py` → `gae`

## Context

GRPO compared an answer with its group. PPO asks a critic what it expected at each token, V[t]. GAE (Schulman 2016) mixes one-step and whole-answer surprises with lam.

## Your task

rewards and values are (B, T) arrays. Go from the last position back: delta = r[t] + gamma * V[t + 1] - V[t], with V after the end 0; A[t] = delta + gamma * lam * A[t + 1]. Return A.

## Example

```python
>>> gae(np.array([[0.0, 1.0]]), np.array([[0.5, 0.5]]), 1.0, 1.0).tolist()
[[0.5, 0.5]]
```

## Predict

> With lam = 0, what does A[t] depend on?

## Check

```bash
forja test llm-from-scratch --stage 174
```

Next: `forja stage llm-from-scratch 175`
