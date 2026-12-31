# Stage 60: Find the copies

**Edit:** `copies.py` → `repeats`

## Context

In sorted order, a piece that is the same as the one before it is a copy. The one before is further left, because equal pieces kept their order.

## Your task

Return the starts of all pieces of k ids that are also further left, sorted.

## Example

```python
>>> repeats([1, 2, 1, 2, 1, 2], 2)
[2, 3, 4]
```

## Predict

> A piece comes three times. How many of its starts are in the answer?

## Check

```bash
forja test llm-from-scratch --stage 60
```

Next: `forja stage llm-from-scratch 61`
