# Stage 99: The model is the reward

**Edit:** `prefer.py` → `dpo_loss`

## Context

DPO (Rafailov et al., 2023) needs no reward model: the reward of an answer is beta * (log pi - log pi_ref), how much more likely the model made it than the frozen model it started from.

## Your task

Return bradley_terry of (chosen - ref_chosen) * beta and (rejected - ref_rejected) * beta. chosen and rejected are Tensors; the refs are arrays.

## Example

```python
>>> round(float(dpo_loss(Tensor([-1.0]), Tensor([-1.0]), np.array([-1.0]), np.array([-1.0]), 0.1).data), 4)
0.6931
```

## Predict

> The model lowers the chosen answer a little, and the rejected one a lot. Does the loss go down?

## Check

```bash
forja test llm-from-scratch --stage 99
```

Next: `forja stage llm-from-scratch 100`
