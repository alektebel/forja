# Stage 20: The frontier

**Edit:** `tune.py` → `frontier`

## Context

An approximate index has a dial (nprobe, later ef). Turned up, it finds more and works more. The frontier is recall and work for each setting.

## Your task

make_search(setting) returns a search(query, k). For each setting, in order, return a row {'setting', 'recall': mean_recall against gold, 'work': work_per_query with counted}.

## Example

```python
>>> c = Counted(dot); make = lambda s: (lambda q, k: [('a', c(q, q))])
>>> frontier(make, [1], [(1.0,)], [['a']], 1, c)
[{'setting': 1, 'recall': 1.0, 'work': 1.0}]
```

## Predict

> As nprobe grows to nlist, what must recall become?

## Check

```bash
forja test vector-index-from-scratch --stage 20
```

Next: `forja stage vector-index-from-scratch 21`
