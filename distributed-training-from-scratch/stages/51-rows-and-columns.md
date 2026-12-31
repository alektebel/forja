# Stage 51: Rows and columns

**Edit:** `grid.py` → `teams`

## Context

Real clusters mix the ways. Imagine the machines as a grid. Each row holds one model, cut into wide layers. Each column holds copies of the same part.

## Your task

The machines are numbered row by row, with `columns` machines in each row. Return two teams: your row, and your column. me.team(list of ranks) makes a small `me` with new numbers from 0.

## Example

```python
>>> async def work(me):
...     row, column = teams(me, 3)
...     return row.ranks, column.ranks
>>> Cluster(6).run(work)[4]
([3, 4, 5], [1, 4])
```

## Predict

> One row should be inside of one computer. Why?

## Check

```bash
forja test distributed-training-from-scratch --stage 51
```

Next: `forja stage distributed-training-from-scratch 52`
