# Stage 43: Train your GPT

**Edit:** `train.py` → `train`

## Context

The real thing: 600 steps, some seconds here and about a minute in a browser. In each scene, who has what is said once and asked again later. The bigram cannot look that far back. Yours must.

## Your task

Make one Random(seed) and one new_state. For each step from 1, draw `size` starts with rng.randrange(len(ids) - cfg.context), build a batch and call train_step with a 20-step warm-up. Return the list of losses.

## Example

```python
>>> train(params, cfg, ids, 600)
[5.9..., 5.8..., ...]
```

## Predict

> The loss starts near 5.8. Where will it be after 600 steps?

## Check

```bash
forja test llm-from-scratch --stage 43
```

Next: `forja stage llm-from-scratch 44`
