# Stage 16: From pairs to clusters

**Edit:** `clusters.py` → `clusters`

## Context

Clusters are the connected components of the duplicate pairs. Documents in no pair are clusters of one.

## Your task

In clusters.py, write clusters(ids, pairs): a sorted list of sorted id lists covering every id once.

## Example edit

```python
groups.setdefault(uf.find(doc_id), []).append(doc_id)
```

## Predict

> Given a~b and b~c, how many clusters do a, b, c, d form?

## Check

```bash
forja test data-curation-from-scratch --stage 16
```

Next: `forja stage data-curation-from-scratch 17`
