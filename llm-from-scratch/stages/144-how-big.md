# Stage 144: How big?

**Edit:** `scaling.py` → `size`

## Context

Scaling laws count weights. Count those in the blocks: at this size the embedding table is most of the model and would hide the rest.

## Your task

Return the number of numbers in all Tensors of params["blocks"].

## Example

```python
>>> size(init_params(Config(vocab=11, width=8, heads=2, layers=1)))
656
```

## Predict

> 656 for width 8. How many for width 16, without running it?

## Check

```bash
forja test llm-from-scratch --stage 144
```

Next: `forja stage llm-from-scratch 145`
