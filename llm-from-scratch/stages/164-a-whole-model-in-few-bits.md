# Stage 164: A whole model in few bits

**Edit:** `quantize.py` → `quantize_model`

## Context

Now round every matrix of a trained model and see what the loss says. The norm gains are small vectors: they stay as they are.

## Your task

Return a copy of params where every matrix (ndim 2) is dequantize(*quant(matrix)). quant is a function of one matrix, like quantize8. Vectors stay. params must not change.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> p = init_params(cfg); bool(abs(quantize_model(p, quantize8)["embed"].data - p["embed"].data).max() < 0.001)
True
```

## Predict

> Which costs more loss on your model: int8 per column, or int4 in groups of 8?

## Check

```bash
forja test llm-from-scratch --stage 164
```

Next: `forja stage llm-from-scratch 165`
