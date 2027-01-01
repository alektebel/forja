# Stage 115: Two numbers

**Edit:** `whole.py` → `scorecard`

## Context

What the chain is worth: the loss on text it never saw, and the share of sums right.

## Your task

Return {"loss": evaluate(params, cfg, val, cfg.context), "sums": accuracy(params, cfg, sums, stop)}.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> sorted(scorecard(init_params(cfg), cfg, list(range(11)) * 6, [([1], [2])], 2))
['loss', 'sums']
```

## Predict

> A model gets all the sums right and its loss on stories is 17. Is it a good model?

## Check

```bash
forja test llm-from-scratch --stage 115
```

Next: `forja stage llm-from-scratch 116`
