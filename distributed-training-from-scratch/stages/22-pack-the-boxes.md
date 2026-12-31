# Stage 22: Pack the boxes

**Edit:** `copies.py` → `buckets`

## Context

The last layer finishes its gradient first, and could already send it. One message for each layer is too many, and one for all is too late. So we pack them into boxes of a good size. PyTorch calls them buckets.

## Your task

Go from the last layer to the first. Put each one into the last bucket, if that then has at most `limit` numbers. Otherwise begin a new one. A layer that is too large alone gets its own bucket. Return lists of layer numbers.

## Example

```python
>>> buckets([5, 5, 5, 5], 10)
[[3, 2], [1, 0]]
>>> buckets([4, 4, 9, 1], 5)
[[3], [2], [1], [0]]
```

## Predict

> Why from the last layer to the first?

## Check

```bash
forja test distributed-training-from-scratch --stage 22
```

Next: `forja stage distributed-training-from-scratch 23`
