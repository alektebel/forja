# Stage 158: A cosine schedule

**Edit:** `schedule.py` → `cosine`

## Context

train() keeps one rate after the warmup. GPT-3 and Llama lower it along half a cosine: big steps to find the valley, small ones to settle in it.

## Your task

Up to step `warm`: lr * step / warm. After it, done = (step - warm) / (steps - warm), and the rate is lr * (floor + (1 - floor) * (1 + cos(pi * done)) / 2).

## Example

```python
>>> cosine(10, 0.1, 100, warm=10), round(cosine(100, 0.1, 100, warm=10), 6)
(0.1, 0.01)
```

## Predict

> Half way between warm and the end, what share of lr is left with floor 0.1?

## Check

```bash
forja test llm-from-scratch --stage 158
```

Next: `forja stage llm-from-scratch 159`
