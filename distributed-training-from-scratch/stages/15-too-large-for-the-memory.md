# Stage 15: Too large for the memory

**Edit:** `one.py` → `accumulate`

## Context

A batch of 64 rows may not fit into memory. But the gradient is a mean over rows. So you can take a few rows at a time, and add up.

## Your task

Cut the rows of x and y with slices into `parts` parts. For each part, compute gradients. Add the loss and the gradients, each times its share of the rows. Return both. You may start with 0.0 in place of each array.

## Example

```python
>>> layers, params = small(); x, y = examples(7, 6)
>>> whole = Cluster(1).run(gradients, layers, params, x, y)[0]
>>> parts = Cluster(1).run(accumulate, layers, params, x, y, 3)[0]
>>> np.allclose(flatten(whole[1]), flatten(parts[1]))
True
```

## Predict

> 7 rows in 3 parts give 3, 2 and 2. What is wrong with dividing the sum by 3?

## Check

```bash
forja test distributed-training-from-scratch --stage 15
```

Next: `forja stage distributed-training-from-scratch 16`
