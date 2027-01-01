# Stage 106: Not too far in one step

**Edit:** `reinforce.py` → `clipped`

## Context

PPO's objective: the ratio of the new probability to the old one, times the advantage. Cut the ratio at 1 +- eps, and keep the smaller of the two, so that one group cannot move the model far.

## Your task

ratio = exp(logp - old). Return minimum(ratio * advantage, clamp(ratio, 1 - eps, 1 + eps) * advantage). exp, minimum and clamp are in engine.py.

## Example

```python
>>> clipped(Tensor(np.log([1.5])), np.zeros(1), np.ones(1)).data.round(3)
array([1.2])
```

## Predict

> A bad answer (A < 0) became much more likely (ratio 1.5). Is it cut?

## Check

```bash
forja test llm-from-scratch --stage 106
```

Next: `forja stage llm-from-scratch 107`
