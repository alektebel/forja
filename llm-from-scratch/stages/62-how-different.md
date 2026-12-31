# Stage 62: How different?

**Edit:** `copies.py` → `edits`

## Context

Before training, the test must be taken out of the training data, or the model has seen the answers. But copies change a little: another name, a full stop more. Count the edits.

## Your task

The fewest changes (add, remove or replace one thing) that turn list or text a into b. Cell j of row i: the changes from a[:i] to b[:j]. Row 0 is 0, 1, ... len(b). A cell is the least of: above + 1, left + 1, above-left + (0 if a[i-1] == b[j-1] else 1). Return the last cell.

## Example

```python
>>> edits("kitten", "sitting")
3
```

## Predict

> How many changes from 'ab' to 'ba'?

## Check

```bash
forja test llm-from-scratch --stage 62
```

Next: `forja stage llm-from-scratch 63`
