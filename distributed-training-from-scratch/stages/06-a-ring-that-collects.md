# Stage 6: A ring that collects

**Edit:** `talk.py` → `all_gather`

## Context

Now everybody has one finished piece, and wants all of them. The same ring, but without adding.

## Your task

Return all pieces, joined in the order of the machines. First send your own piece to the right. In each further step, send what you got in the last step. The pieces may have different lengths.

## Example

```python
>>> pieces = [np.array([1, 2]), np.array([3]), np.array([4])]
>>> [x.tolist() for x in Cluster(3).run(all_gather, Each(pieces))]
[[1, 2, 3, 4], [1, 2, 3, 4], [1, 2, 3, 4]]
```

## Predict

> How do you know whose piece it is that comes in step 3?

## Check

```bash
forja test distributed-training-from-scratch --stage 6
```

Next: `forja stage distributed-training-from-scratch 7`
