# Stage 2: One tells everybody

**Edit:** `talk.py` → `broadcast`

## Context

At the start all machines need the same weights, those of machine 0. It could send them to each one, but whoever has them can help. So 1 machine knows it, then 2, then 4, then 8.

## Your task

Return the x of machine 0 on every machine. In each round, every machine that has x sends it to one that does not: machine r to machine r + have, if that exists. Then `have` doubles.

## Example

```python
>>> cluster = Cluster(8)
>>> cluster.run(broadcast, Each(list("abcdefgh")))
['a', 'a', 'a', 'a', 'a', 'a', 'a', 'a']
>>> round(cluster.now, 1)
3.0
```

## Predict

> How many rounds are needed for 1000 machines?

## Check

```bash
forja test distributed-training-from-scratch --stage 2
```

Next: `forja stage distributed-training-from-scratch 3`
