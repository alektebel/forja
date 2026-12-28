# Stage 30: Cut the thread

**Edit:** `layers.py` → `detach`

## Context

Sometimes you want a number without its history: for example, an answer that you only want to show. While somebody remembers how it was made, all arrays before it stay in memory.

## Your task

Return a new Tensor with the same data, without inputs and without `back`.

## Example

```python
>>> x = Tensor([1, 2])
>>> y = detach(x * 2)
>>> y.data, y.inputs
(array([2., 4.]), ())
```

## Predict

> You detach a Tensor in the middle of a network. Which weights stop learning?

## Check

```bash
forja test autograd-from-scratch --stage 30
```

Next: `forja stage autograd-from-scratch 31`
