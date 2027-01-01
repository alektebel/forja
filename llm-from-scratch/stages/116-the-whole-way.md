# Stage 116: The whole way

**Edit:** `whole.py` → `end_to_end`

## Context

Everything, once: the web cleaned, a model pretrained on it, tuned with replay, reinforced. `python3 llm.py` ends with it.

## Your task

val = encode(val_text, merges). ids = web_ids(merges, val_text.splitlines()). base = pretrain(ids, cfg, steps[0]). tuned = post_train(base, ..., steps[1], steps[2], replay(ids, keep, 40)). Return (scorecard of base, scorecard of tuned).

## Example

```python
>>> callable(end_to_end)
True
```

## Predict

> Which step would you change first to get both numbers better?

## Check

```bash
forja test llm-from-scratch --stage 116
```

Next: `forja stage llm-from-scratch 117`
