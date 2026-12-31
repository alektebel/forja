# Stage 53: Everybody to everybody

**Edit:** `experts.py` → `all_to_all`

## Context

The last pattern: each machine has something different for every other one. Large models with experts do this in each layer.

## Your task

parts[i] is for machine i. Return a list, in which entry i came from machine i. Your own part stays with you. Send first to the machine right after you, then to the next one, so that nobody gets everything at once.

## Example

```python
>>> Cluster(3).run(all_to_all, Each([["aa", "ab", "ac"], ["ba", "bb", "bc"], ["ca", "cb", "cc"]]))
[['aa', 'ba', 'ca'], ['ab', 'bb', 'cb'], ['ac', 'bc', 'cc']]
```

## Predict

> All send to machine 0 first, then to machine 1. Why is that slower?

## Check

```bash
forja test distributed-training-from-scratch --stage 53
```

Next: `forja stage distributed-training-from-scratch 54`
