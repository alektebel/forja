# Stage 159: Warmup, stable, decay

**Edit:** `schedule.py` → `wsd`

## Context

A cosine must know the length of the run. WSD (MiniCPM, DeepSeek V3) stays flat and falls only at the end, so a run can be stopped and cooled down at any step.

## Your task

Up to step `warm`: lr * step / warm. After it: lr times the smaller of 1 and (steps - step) / (cool * steps). It is flat, then falls in a line to 0 at the last step.

## Example

```python
>>> wsd(50, 0.1, 100, warm=10), wsd(90, 0.1, 100, warm=10)
(0.1, 0.05)
```

## Predict

> You want the loss after 300, 600 and 900 steps. How many runs does each schedule need?

## Check

```bash
forja test llm-from-scratch --stage 159
```

Next: `forja stage llm-from-scratch 160`
