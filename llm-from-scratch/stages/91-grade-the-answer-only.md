# Stage 91: Grade the answer only

**Edit:** `tune.py` → `masked_loss`

## Context

Sum -log p where the mask is 1, and divide by how many 1s there are.

## Your task

Return -(token_logprobs(logits, targets) * mask).sum() / mask.sum(), as a Tensor.

## Example

```python
>>> float(masked_loss(Tensor(np.zeros((1, 2, 4))), np.array([[0, 3]]), np.array([[0, 1]])).data).__round__(3)
1.386
```

## Predict

> Divided by all tokens instead, what happens to rows with short answers?

## Check

```bash
forja test llm-from-scratch --stage 91
```

Next: `forja stage llm-from-scratch 92`
