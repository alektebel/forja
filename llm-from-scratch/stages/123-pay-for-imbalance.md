# Stage 123: Pay for imbalance

**Edit:** `experts.py` → `balance_loss`

## Context

Switch Transformer (Fedus et al. 2021) adds a loss that is smallest when the work is even: E times the sum over experts of load times mean router probability.

## Your task

p = softmax(logits) averaged over all tokens: (E,). Return (p * load(chosen)).sum() * E, a Tensor.

## Example

```python
>>> float(balance_loss(Tensor(np.zeros((1, 2, 2))), np.array([[[True, False], [False, True]]])).data)
1.0
```

## Predict

> load has no gradient. How does this loss still move the router?

## Check

```bash
forja test llm-from-scratch --stage 123
```

Next: `forja stage llm-from-scratch 124`
