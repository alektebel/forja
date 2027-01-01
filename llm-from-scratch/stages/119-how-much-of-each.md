# Stage 119: How much of each

**Edit:** `experts.py` → `gates`

## Context

The chosen experts' outputs are mixed by the softmax of their scores. The others get 0.

## Your task

Return softmax(fill(logits, ~chosen, -inf)). logits is a Tensor, chosen a bool array.

## Example

```python
>>> gates(Tensor([[[0.0, 0.0, 5.0]]]), np.array([[[True, True, False]]])).data
array([[[0.5, 0.5, 0. ]]])
```

## Predict

> The router learns only through the gates. What does it learn about the experts it did not choose?

## Check

```bash
forja test llm-from-scratch --stage 119
```

Next: `forja stage llm-from-scratch 120`
