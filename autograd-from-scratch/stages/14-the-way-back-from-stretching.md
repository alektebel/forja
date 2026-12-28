# Stage 14: The way back from stretching

**Edit:** `tensor.py` → `shrink`

## Context

One Python object for each number is slow. From now on one object holds a whole array. NumPy can add a row to a matrix: it uses the row again and again. On the way back, all these uses must be added up.

## Your task

`grad` has the shape of the result, and `shape` is that of an input that NumPy stretched. First sum over axis 0 while grad has too many axes. Then, where `shape` has a 1, sum over that axis and keep it.

## Example

```python
>>> shrink(np.ones((3, 2)), (2,))
array([3., 3.])
>>> shrink(np.ones((3, 2)), (3, 1))
array([[2.],
       [2.],
       [2.]])
```

## Predict

> You add one number to a matrix of 3 x 2. How much does the total of the result grow if this one number grows by 1?

## Check

```bash
forja test autograd-from-scratch --stage 14
```

Next: `forja stage autograd-from-scratch 15`
