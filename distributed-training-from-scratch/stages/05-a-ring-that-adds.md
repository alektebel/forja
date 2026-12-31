# Stage 5: A ring that adds

**Edit:** `talk.py` → `reduce_scatter`

## Context

Cut x into one piece for each machine. Every piece travels round the ring, and each machine adds its own part to it. At the end you hold the finished sum of one piece. All wires work all the time.

## Your task

In step 1, send piece rank - 1 to the right, and add what comes from the left to your piece rank - 2. In each further step both numbers are one lower. After size - 1 steps, return piece rank. Do not change x.

## Not in this stage

- The sum of floats depends a little on the order. Here all are close enough.

## Example

```python
>>> x = [np.array([1, 2, 3]), np.array([10, 20, 30]), np.array([100, 200, 300])]
>>> [piece.tolist() for piece in Cluster(3).run(reduce_scatter, Each(x))]
[[111], [222], [333]]
```

## Predict

> x has 1000 numbers and there are 10 machines. How many numbers does each one send?

## Check

```bash
forja test distributed-training-from-scratch --stage 5
```

Next: `forja stage distributed-training-from-scratch 6`
