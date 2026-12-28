# Stage 25: After the last number comes 0

**Edit:** `segments.py` → `ahead`

## Context

The numbers of the bytes go up to 4294967295, and then begin again at 0. So 3 can be later than 4294967290. Two numbers of one connection are never far apart, and that helps.

## Your task

Return how far `a` is ahead of `b`, negative if it is behind. Of the two ways around the circle, take the shorter one.

## Example

```python
>>> ahead(10, 7), ahead(7, 10)
(3, -3)
>>> ahead(3, 4294967290)
9
```

## Predict

> On a clock with 12 hours: is 1 before or after 11? What did you assume?

## Check

```bash
forja test tcp-ip-from-scratch --stage 25
```

Next: `forja stage tcp-ip-from-scratch 26`
