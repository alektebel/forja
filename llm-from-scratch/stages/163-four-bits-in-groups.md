# Stage 163: Four bits, in groups

**Edit:** `quantize.py` → `quantize4`

## Context

Four bits give only 15 steps, -7 to 7. One scale for a whole column wastes most of them, so GPTQ and AWQ give each group of rows of a column its own scale.

## Your task

As quantize8 with 7 in place of 127, but one scale per `group` rows of each column. Return q (the shape of w, int8) and scale (rows // group, cols).

## Example

```python
>>> q, scale = quantize4(np.array([[0.7], [-0.35], [0.1], [0.2]]), group=2)
>>> q.tolist(), scale.round(4).tolist()
([[7], [-4], [4], [7]], [[0.1], [0.0286]])
```

## Predict

> Smaller groups: better or worse loss, and how many more bytes?

## Check

```bash
forja test llm-from-scratch --stage 163
```

Next: `forja stage llm-from-scratch 164`
