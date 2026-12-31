# Stage 18: Who takes which rows?

**Edit:** `data.py` → `my_rows`

## Context

In each step, all machines together take `batch` rows. The rows depend only on the step, not on the number of machines. That will save you when one of them breaks.

## Your task

An epoch has count // batch steps, and the rest of the rows is left out. Find the epoch of this step, and take its order. Take the `batch` rows of this step from it. Return every size-th of them, beginning with number `rank`.

## Example

```python
>>> [my_rows(0, 10, 4, rank, 2) for rank in (0, 1)] == [order(10, 0)[0:4:2], order(10, 0)[1:4:2]]
True
>>> my_rows(2, 10, 4, 0, 1) == order(10, 1)[:4]
True
```

## Predict

> The run stops at step 1000. What must you write down to go on with the right rows?

## Check

```bash
forja test distributed-training-from-scratch --stage 18
```

Next: `forja stage distributed-training-from-scratch 19`
