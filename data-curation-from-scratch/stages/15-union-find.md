# Stage 15: Union-find

**Edit:** `clusters.py` → `UnionFind.find, UnionFind.union`

## Context

If a~b and b~c, all three are one cluster even if a and c were never compared. Union-find merges sets in near-linear time.

## Your task

In clusters.py, write UnionFind.find (unseen ids are their own set; compress paths) and UnionFind.union (the smaller root by < becomes the root).

## Example edit

```python
self.parent.setdefault(x, x)
```

## Predict

> Why make the smaller id the root?

## Check

```bash
forja test data-curation-from-scratch --stage 15
```

Next: `forja stage data-curation-from-scratch 16`
