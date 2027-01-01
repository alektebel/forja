# Stage 133: Every pass readable

**Edit:** `looped.py` → `looped_loss`

## Context

If only the last pass is graded, the early ones need not make sense. Grade the mean of all.

## Your task

Return the mean over passes of cross_entropy(scores(params, state), y). scores is in ahead.py.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> float(looped_loss(init_params(cfg), cfg, np.array([[1]]), np.array([[2]]), 2).data) > 0
True
```

## Predict

> Does grading the early passes cost the last one anything?

## Check

```bash
forja test llm-from-scratch --stage 133
```

Next: `forja stage llm-from-scratch 134`
