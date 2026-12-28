# Stage 25: Look something up

**Edit:** `tensor.py` → `Tensor.__getitem__`

## Context

A GPT has a table with one row for each character, and takes the rows of those in the text. If a character is there twice, its row was used twice.

## Your task

Return self.data[index] as a Tensor. `back` makes zeros with the shape of self and adds each part of grad where it came from. np.add.at(array, index, grad) does this, also if a place appears twice.

## Example

```python
>>> table = Tensor([[1, 2], [3, 4], [5, 6]])
>>> table[[0, 0, 2]].back(np.ones((3, 2)))[0]
array([[2., 2.],
       [0., 0.],
       [1., 1.]])
```

## Predict

> zeros[index] += grad looks the same. What would it give in the example?

## Check

```bash
forja test autograd-from-scratch --stage 25
```

Next: `forja stage autograd-from-scratch 26`
