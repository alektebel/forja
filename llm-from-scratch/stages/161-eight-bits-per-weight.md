# Stage 161: Eight bits per weight

**Edit:** `quantize.py` → `quantize8`

## Context

Writing a token reads every weight. In 8 bits a model is 4x smaller than in 32, and reads 4x faster. Symmetric int8: each column gets one scale, so that its largest weight becomes 127.

## Your task

Return (q, scale): scale is max |w| of each column / 127, as a (1, cols) array, with 1 for a column of zeros. q is round(w / scale) as int8.

## Example

```python
>>> q, scale = quantize8(np.array([[0.5], [-1.27]]))
>>> q.tolist(), scale.round(4).tolist()
([[50], [-127]], [[0.01]])
```

## Predict

> One weight of a column is 100 times larger than the rest. What happens to the rest?

## Check

```bash
forja test llm-from-scratch --stage 161
```

Next: `forja stage llm-from-scratch 162`
