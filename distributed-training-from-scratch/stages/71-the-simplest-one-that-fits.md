# Stage 71: The simplest one that fits

**Edit:** `budget.py` → `choose`

## Context

The ways that need less memory send more messages, wait more, and are harder to repair at three in the morning. So take one only if you must.

## Your task

Return the first of WAYS with which each machine needs at most `room` numbers. If none fits, return None.

## Example

```python
>>> choose([10, 40, 50], 4, 300), choose([10, 40, 50], 4, 100)
('share_update', None)
```

## Predict

> Nothing fits. What else have you built that can help?

## Check

```bash
forja test distributed-training-from-scratch --stage 71
```

You finished the course.
