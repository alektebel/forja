# Stage 162: Back to numbers

**Edit:** `quantize.py` → `dequantize`

## Context

The model computes with q * scale. A scale may be shared by all rows of a column, or by a group of rows.

## Your task

Return q * scale, where scale has fewer rows than q: each row of scale serves len(q) // len(scale) rows of q in turn (first rows first).

## Example

```python
>>> dequantize(np.array([[1], [2], [3], [4]]), np.array([[0.5], [10.0]])).tolist()
[[0.5], [1.0], [30.0], [40.0]]
```

## Predict

> What is the largest error dequantize(*quantize8(w)) can make on one weight?

## Check

```bash
forja test llm-from-scratch --stage 162
```

Next: `forja stage llm-from-scratch 163`
