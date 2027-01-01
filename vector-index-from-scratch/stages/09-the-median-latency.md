# Stage 9: The median latency

**Edit:** `measure.py` → `median_latency`

## Context

One slow query (the garbage collector, a cold cache) moves the mean. The median is what a typical query waits.

## Your task

Time search(query, k) once per query with timed, and return the median of the seconds.

## Example

```python
>>> clock = Clock()
>>> median_latency(lambda q, k: clock.tick(q), [1.0, 9.0, 2.0], 5, clock)
2.0
```

## Predict

> Times 1, 2 and 90 ms: what are the mean and the median?

## Check

```bash
forja test vector-index-from-scratch --stage 9
```

Next: `forja stage vector-index-from-scratch 10`
