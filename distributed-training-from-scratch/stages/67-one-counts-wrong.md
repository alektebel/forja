# Stage 67: One counts wrong

**Edit:** `survive.py` → `odd_ones`

## Context

Some machines do not die. They just compute a wrong number now and then, without an error. All copies of the weights must be the same, to the last bit. So compare them.

## Your task

Return the ranks whose flat weights are not what most machines have. Do not send the weights: make a mark with zlib.crc32(flat.tobytes()), and send that. If all are the same, return an empty list.

## Example

```python
>>> good, bad = np.ones(5), np.array([1, 1, 1, 1, 1 + 1e-15])
>>> Cluster(4).run(odd_ones, Each([good, bad, good, good]))[0]
[1]
```

## Predict

> Two machines, and their marks are different. What can you say?

## Check

```bash
forja test distributed-training-from-scratch --stage 67
```

Next: `forja stage distributed-training-from-scratch 68`
