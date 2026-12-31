# Stage 71: Did it help?

**Edit:** `refine.py` → `try_out`

## Context

A filter is good if a model learns more from it. So train the same small model, for the same number of steps, once on each text, and look at the loss on text that was in neither.

## Your task

For each seed: a new model init_params(cfg, seed), trained with train(..., steps, seed=seed), then its loss on `test` with evaluate and cfg.context. cfg is Config(vocab=vocab). Return the mean of the losses.

## Example

```python
>>> ids = list(range(40)) * 10
>>> 0 < try_out(ids, ids[:100], 40, steps=2, seeds=(0,)) < 4
True
```

## Predict

> Two filters differ by 0.01 in loss. What do you need before you believe it?

## Check

```bash
forja test llm-from-scratch --stage 71
```

Next: `forja stage llm-from-scratch 72`
