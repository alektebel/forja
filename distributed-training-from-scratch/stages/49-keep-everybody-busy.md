# Stage 49: Keep everybody busy

**Edit:** `line.py` → `plan`

## Context

With one batch, only one machine works at a time. With many small ones, all can work. But what was fed must be kept until it comes back, so begin to go back as early as you can.

## Your task

Return a list of ("feed", i) and ("back", i) for batches 0 to parts - 1. First feed as many as there are machines after you. Then, again and again: feed one more, if there is one, and take the oldest one back.

## Example

```python
>>> plan(0, 2, 3)
[('feed', 0), ('feed', 1), ('back', 0), ('feed', 2), ('back', 1), ('back', 2)]
>>> plan(1, 2, 3)
[('feed', 0), ('back', 0), ('feed', 1), ('back', 1), ('feed', 2), ('back', 2)]
```

## Predict

> How many batches does machine 0 have to keep at the same time, with 8 machines?

## Check

```bash
forja test distributed-training-from-scratch --stage 49
```

Next: `forja stage distributed-training-from-scratch 50`
