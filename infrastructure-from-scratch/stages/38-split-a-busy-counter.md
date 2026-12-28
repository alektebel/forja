# Stage 38: Split a busy counter

**Edit:** `clicks.py` → `bump`

## Context

One link goes round the world, and all its clicks go to one row. A row accepts one write at a time, so the writes queue up. Use several rows, called shards, for the same counter.

## Your task

Choose one of the rows (code, 0) to (code, shards - 1) and add clicks to it. r is a random number from 0 up to 1, never 1 itself. A row that does not exist yet starts at 0.

## Example

```python
>>> rows = {}
>>> bump(rows, 'a', 5, shards=4, r=0.6)
>>> rows
{('a', 2): 5}
```

## Predict

> With 10 rows, how much faster can you write? And what gets slower?

## Check

```bash
forja test infrastructure-from-scratch --stage 38
```

Next: `forja stage infrastructure-from-scratch 39`
