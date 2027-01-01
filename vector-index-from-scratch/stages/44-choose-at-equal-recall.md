# Stage 44: Choose at equal recall

**Edit:** `compare.py` → `choose`

## Context

Each index, tuned to a target recall, gives a row: name, recall, work, bytes. Compare only rows that reach the floor; a fast index that misses half the answer is not fast.

## Your task

Return the name of the row with the smallest row[by] among rows with recall >= floor; on a tie, the name that sorts first. None reaches it: ValueError.

## Example

```python
>>> choose([{'name': 'a', 'recall': 0.5, 'work': 1}, {'name': 'b', 'recall': 0.9, 'work': 9}], 0.8, 'work')
'b'
```

## Predict

> int8 needs 16 bytes at recall 0.85; HNSW 120 bytes at 0.97. With a floor of 0.9 and by = 'bytes', which?

## Check

```bash
forja test vector-index-from-scratch --stage 44
```

You finished the course.
