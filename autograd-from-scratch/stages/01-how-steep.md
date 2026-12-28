# Stage 1: How steep?

**Edit:** `slope.py` → `slope`

## Context

A network has many weights, and learning means: move each one a little in the right direction. Which direction is right? The slope tells you. The simplest way to find it is to try.

## Your task

Return how steep `f` is at `x`: the difference between f(x + step) and f(x - step), divided by the distance between the two places.

## Example

```python
>>> round(slope(lambda x: x * x, 3), 4)
6.0
```

## Predict

> The slope of the error for one weight is 6. Should the weight grow or shrink?

## Check

```bash
forja test autograd-from-scratch --stage 1
```

Next: `forja stage autograd-from-scratch 2`
