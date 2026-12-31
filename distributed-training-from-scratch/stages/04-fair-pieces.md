# Stage 4: Fair pieces

**Edit:** `talk.py` → `slices`

## Context

A tree sends the whole array in every round. For long arrays it is better to cut them, so that each machine does an equal part of the work.

## Your task

Return a list of `parts` slices that cover 0 to length, in order, without a hole. Their lengths differ by at most 1, and the longer ones come first. Give each slice a start and a stop.

## Example

```python
>>> slices(10, 3)
[slice(0, 4, None), slice(4, 7, None), slice(7, 10, None)]
```

## Predict

> What do you get for 3 numbers and 5 machines?

## Check

```bash
forja test distributed-training-from-scratch --stage 4
```

Next: `forja stage distributed-training-from-scratch 5`
