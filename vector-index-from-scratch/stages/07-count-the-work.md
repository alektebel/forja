# Stage 7: Count the work

**Edit:** `measure.py` → `work_per_query`

## Context

A search's work is how many vectors it scores. world.Counted wraps the score function and counts each call in .calls, so the same number comes out on any machine.

## Your task

search(query, k) uses counted as its score. Set counted.calls to 0, run search once per query, and return the mean number of calls per query.

## Example

```python
>>> c = Counted(dot); s = lambda q, k: [c(q, q), c(q, q)]
>>> work_per_query(s, [(1.0,), (2.0,)], 1, c)
2.0
```

## Predict

> An exact scan of 1,000 vectors: what work per query?

## Check

```bash
forja test vector-index-from-scratch --stage 7
```

Next: `forja stage vector-index-from-scratch 8`
