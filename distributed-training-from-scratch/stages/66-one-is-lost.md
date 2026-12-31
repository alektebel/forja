# Stage 66: One is lost

**Edit:** `survive.py` → `keep_going`

## Context

Now a machine dies in the middle of a step. All others wait for its message, so the whole run ends. That is normal. Start again, with those who are left.

## Your task

make(size) gives a cluster. Return make(size).run(work, *args). If it raises Died, try again with one machine less, as often as needed. Other errors are mistakes in the program: let them through.

## Example

```python
>>> layers, params = small(); x, y = examples(); folder = tempfile.mkdtemp()
>>> make = lambda size: Cluster(size, dies={2: 900} if size == 4 else {})
>>> weights = keep_going(make, 4, train, layers, params, x, y, folder, 12)
>>> len(weights), np.allclose(weights[0], Cluster(1).run(train, layers, params, x, y, tempfile.mkdtemp(), 12)[0])
(3, True)
```

## Predict

> Which work is lost, and which number decides how much?

## Check

```bash
forja test distributed-training-from-scratch --stage 66
```

Next: `forja stage distributed-training-from-scratch 67`
