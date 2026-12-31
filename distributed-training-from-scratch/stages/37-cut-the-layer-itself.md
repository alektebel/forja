# Stage 37: Cut the layer itself

**Edit:** `wide.py` → `cut`

## Context

Until now every machine did whole layers with its own rows. Now they share the same rows, and each does a part of the layer. The width between the two multiplications is cut: heads in Attention, neurons in Think.

## Your task

Return the part of machine `rank` as a new dict. Arrays in COLUMNS: your slice of the columns. Arrays in ROWS: your slice of the rows. All others stay whole.

## Not in this stage

- The number of machines must divide the number of heads.

## Example

```python
>>> w = {"gain": np.ones(2), "up": np.arange(8).reshape(2, 4), "down": np.arange(8).reshape(4, 2)}
>>> cut(w, 1, 2)
{'gain': array([1., 1.]), 'up': array([[2, 3],
       [6, 7]]), 'down': array([[4, 5],
       [6, 7]])}
```

## Predict

> Why is `up` cut one way, and `down` the other way?

## Check

```bash
forja test distributed-training-from-scratch --stage 37
```

Next: `forja stage distributed-training-from-scratch 38`
