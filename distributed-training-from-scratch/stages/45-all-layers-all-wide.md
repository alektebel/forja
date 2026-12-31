# Stage 45: All layers, all wide

**Edit:** `wide.py` → `forward_all`

## Context

Now the whole model. The table and the last layer are special, and all others use your forward.

## Your task

Look up x with params[0]["table"]. Then forward for all layers but the first and the last. The last layer works alone, with its own forward and me.do. Return its scores, and what was saved, one entry for each layer. For the first, save x.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> parts = Each([[cut(w, rank, 2) for w in params] for rank in range(2)])
>>> scores, saved = Cluster(2).run(forward_all, layers, parts, x)[1]
>>> scores.shape, len(saved)
((2, 5, 10), 6)
```

## Predict

> Why does the last layer need no sum?

## Check

```bash
forja test distributed-training-from-scratch --stage 45
```

Next: `forja stage distributed-training-from-scratch 46`
