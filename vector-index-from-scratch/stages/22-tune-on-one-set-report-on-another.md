# Stage 22: Tune on one set, report on another

**Edit:** `tune.py` → `tune_and_report`

## Context

The setting chosen on some queries does a bit worse on queries it never saw. Report both, so the gap is in the output.

## Your task

tune and held_out are (queries, gold) pairs. Choose the setting with frontier and smallest_setting on tune. Return {'setting', 'tune_recall', 'held_out_recall'}: its mean_recall on each set.

## Example

```python
>>> make = lambda s: (lambda q, k: [('a', 1.0)])
>>> tune_and_report(make, [1], ([1], [['a']]), ([2], [['b']]), 1, 0.5, Counted(dot))['held_out_recall']
0.0
```

## Predict

> Which number would a paper that tuned on its test set print?

## Check

```bash
forja test vector-index-from-scratch --stage 22
```

Next: `forja stage vector-index-from-scratch 23`
