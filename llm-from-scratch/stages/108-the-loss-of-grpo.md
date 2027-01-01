# Stage 108: The loss of GRPO

**Edit:** `reinforce.py` → `grpo_loss`

## Context

Per token: clipped minus beta times kl. Each answer gets the mean over its own tokens, then the answers are averaged. Minus, because apply goes down.

## Your task

gain = (clipped(logp, old, advantage) - kl(logp, ref) * beta) * mask. Return -(gain.sum(1) / mask.sum(1)).mean().

## Not in this stage

- Dr. GRPO: divide by a constant instead of each answer's length.

## Example

```python
>>> lp = Tensor(np.zeros((1, 2)))
>>> float(grpo_loss(lp, np.zeros((1, 2)), np.zeros((1, 2)), np.ones((1, 1)), np.array([[1, 1]])).data)
-1.0
```

## Predict

> Averaged per answer, a long wrong answer is pushed down less per token than a short one. Why?

## Check

```bash
forja test llm-from-scratch --stage 108
```

Next: `forja stage llm-from-scratch 109`
