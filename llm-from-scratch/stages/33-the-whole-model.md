# Stage 33: The whole model

**Edit:** `model.py` → `forward`

## Context

Stack the layers and turn the final vectors into a score for each token of the vocabulary.

## Your task

Embed the ids, run every block, apply rmsnorm with params['norm'], and multiply by the embedding table with its axes swapped.

## Example

```python
>>> forward(params, cfg, ids).shape      # ids is (2, 4)
(2, 4, vocab)
```

## Predict

> Every position gives scores. What is position 0 trying to predict?

## Check

```bash
forja test llm-from-scratch --stage 33
```

Next: `forja stage llm-from-scratch 34`
