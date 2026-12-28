# Stage 26: How many numbers?

**Edit:** `segments.py` → `size`

## Context

A connection begins with SYN and ends with FIN. These two must not get lost either, so each of them uses a number, as if it were a byte.

## Your task

Return how many numbers this segment uses: one for each byte of data, one for SYN, and one for FIN.

## Example

```python
>>> size(Segment(1, 2, 1000, 0, SYN, 8000))
1
>>> size(Segment(1, 2, 1001, 7, FIN | ACK, 8000, b"hi"))
3
```

## Predict

> An ACK alone uses no number. What does this mean if it gets lost?

## Check

```bash
forja test tcp-ip-from-scratch --stage 26
```

Next: `forja stage tcp-ip-from-scratch 27`
