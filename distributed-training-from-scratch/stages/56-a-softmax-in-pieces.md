# Stage 56: A softmax in pieces

**Edit:** `ring.py` → `take_in`

## Context

A text with a million tokens does not fit into one machine. Each has a part of the keys and values. So you must compute attention without ever seeing all scores together.

## Your task

state is (top, weight, mix): the best score so far for each query, shape (queries, 1), the sum of exp(score - top), and the sum of exp(score - top) * v. Add new scores (queries, keys) and their v. If top grows, the old sums shrink by exp(old top - new top). Return the new state.

## Example

```python
>>> state = take_in((-np.inf, 0.0, 0.0), np.array([[5.0]]), np.array([[10.0]]))
>>> top, weight, mix = take_in(state, np.array([[5.0]]), np.array([[20.0]]))
>>> (mix / weight).tolist()
[[15.0]]
```

## Predict

> Why do you need top at all?

## Check

```bash
forja test distributed-training-from-scratch --stage 56
```

Next: `forja stage distributed-training-from-scratch 57`
