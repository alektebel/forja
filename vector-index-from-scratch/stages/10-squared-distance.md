# Stage 10: Squared distance

**Edit:** `kmeans.py` → `squared_l2`

## Context

k-means groups vectors by distance. Distances are only compared, so the square root can be left out: it does not change which is nearer.

## Your task

Return the sum of (x - y) squared over the pairs of numbers of a and b.

## Example

```python
>>> squared_l2((0.0, 0.0), (1.0, 2.0))
5.0
```

## Predict

> Which is nearer to (0, 0): (3, 0) or (2, 2)?

## Check

```bash
forja test vector-index-from-scratch --stage 10
```

Next: `forja stage vector-index-from-scratch 11`
