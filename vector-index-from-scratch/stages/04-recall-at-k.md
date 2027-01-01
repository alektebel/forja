# Stage 4: Recall at k

**Edit:** `exact.py` → `recall_at_k`

## Context

Is a search good? Count how much of the right answer it found. 'It looks right' is not a number.

## Your task

Return the share of the relevant keys that are among the first k retrieved keys. With no relevant keys at all, return 1.0 (nothing was missed).

## Example

```python
>>> recall_at_k(['a', 'b'], ['b', 'x', 'a'], 2)
0.5
```

## Predict

> One relevant key, found first, with k = 10: is recall 1.0 or 0.1?

## Check

```bash
forja test vector-index-from-scratch --stage 4
```

Next: `forja stage vector-index-from-scratch 5`
