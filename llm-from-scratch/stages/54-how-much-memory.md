# Stage 54: How much memory?

**Edit:** `copies.py` → `bloom_shape`

## Context

The web is full of copies. To find them, you must remember every group of words you have read: far too many for a set. A Bloom filter keeps a row of bits, and sets a few of them for each thing.

## Your task

Return (bits, marks) for `count` things, so that only `error` of the unknown things look known. marks = -ln(error) / ln(2). bits = -marks * count / ln(1 - error ** (1 / marks)). Round both up.

## Example

```python
>>> bloom_shape(1000, 0.01)
(9593, 7)
```

## Predict

> How many bits for each thing do you need for an error of 1 in 100?

## Check

```bash
forja test llm-from-scratch --stage 54
```

Next: `forja stage llm-from-scratch 55`
