# Stage 65: The whole training

**Edit:** `survive.py` → `train`

## Context

Now everything comes together: the rows of each step, the gradients, their mean, the shared Adam, and a checkpoint from time to time.

## Your task

Resume. For each step up to `steps`: take my_rows (count is len(x)), compute the gradients, take their mean over the tokens of all machines with weigh, flatten it, and share_update. If step + 1 is a multiple of `every`, save your pieces of weights, m and v as step + 1. Return the flat weights.

## Example

```python
>>> layers, params = small(); x, y = examples(); folder = tempfile.mkdtemp()
>>> a = Cluster(4).run(train, layers, params, x, y, folder, 10)[0]
>>> b = Cluster(3).run(train, layers, params, x, y, folder, 12)[0]
>>> newest(folder), np.allclose(b, Cluster(1).run(train, layers, params, x, y, tempfile.mkdtemp(), 12)[0])
(10, True)
```

## Predict

> Why is it saved as step + 1, and not as step?

## Check

```bash
forja test distributed-training-from-scratch --stage 65
```

Next: `forja stage distributed-training-from-scratch 66`
