# Stage 90: How sure of each target?

**Edit:** `tune.py` → `token_logprobs`

## Context

The loss of pretraining averaged over all tokens. Now you need the log probability of each target on its own: to mask it here, and later to compare answers.

## Your task

Return a (B, T) Tensor: log_softmax(logits), picked at each target. Index the Tensor, so that gradients flow.

## Example

```python
>>> token_logprobs(Tensor(np.zeros((1, 2, 4))), np.array([[0, 3]])).data.round(3)
array([[-1.386, -1.386]])
```

## Predict

> What is the log probability of a target when all 4 scores are equal?

## Check

```bash
forja test llm-from-scratch --stage 90
```

Next: `forja stage llm-from-scratch 91`
