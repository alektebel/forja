# Stage 37: Quantize a batch

**Edit:** `vq.py` → `quantize`

## Context

A batch of encoder vectors becomes a batch of indices (the tokens) and the code vectors the decoder sees.

## Your task

In vq.py, write quantize(): (indices, copies of the chosen codes).

## Example edit

```python
ids = [nearest(v, codebook) for v in vectors]
return ids, [list(codebook[i]) for i in ids]
```

## Predict

> Why return copies of the codes?

## Check

```bash
forja test video-world-model-from-scratch --stage 37
```

Next: `forja stage video-world-model-from-scratch 38`
