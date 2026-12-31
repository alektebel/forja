# Stage 62: How different?

**Edit:** `copies.py` → `edits`

## Context

Before training, the test must be taken out of the training data, or the model has seen the answers. But copies change a little: another name, a full stop more. Count the edits.

## Your task

Return the smallest number of changes that turn list (or text) a into b. A change adds, removes or replaces one thing. Fill the table row by row, keeping only the last row.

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
