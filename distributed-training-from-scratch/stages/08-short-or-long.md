# Stage 8: Short or long?

**Edit:** `talk.py` → `total`

## Context

The ring sends little, but it needs 2 * (size - 1) steps, and each step waits for the wire. For a single number, that is silly. Real libraries also choose by length.

## Your task

Return the sum of all x on every machine. If x has fewer than SHORT numbers, use reduce and then broadcast. Otherwise use all_reduce. x is an array of any shape, and the answer has the same one. One number goes as np.array(3.0).

## Example

```python
>>> cluster = Cluster(8)
>>> cluster.run(total, np.array(1.0))[5], round(cluster.now, 2)
(np.float64(8.0), 6.06)
>>> _ = cluster.run(all_reduce, np.ones(8)); round(cluster.now, 2)
14.14
```

## Predict

> The wires get 10 times faster, but the way is as long as before. Should SHORT grow or shrink?

## Check

```bash
forja test distributed-training-from-scratch --stage 8
```

Next: `forja stage distributed-training-from-scratch 9`
