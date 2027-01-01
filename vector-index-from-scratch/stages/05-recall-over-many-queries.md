# Stage 5: Recall over many queries

**Edit:** `exact.py` → `mean_recall`

## Context

One query proves little. An evaluation set is a list of queries, each with its own list of relevant keys.

## Your task

search(query, k) returns rows (key, score). Return the mean recall@k over the queries; gold[i] holds the relevant keys of queries[i].

## Example

```python
>>> mean_recall(lambda q, k: [(q, 1.0)], ['a', 'b'], [['a'], ['c']], 1)
0.5
```

## Predict

> Query 1 finds its only relevant key; query 2 finds 1 of its 4. What is the mean recall?

## Check

```bash
forja test vector-index-from-scratch --stage 5
```

Next: `forja stage vector-index-from-scratch 6`
