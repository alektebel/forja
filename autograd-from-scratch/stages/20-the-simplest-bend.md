# Stage 20: The simplest bend

**Edit:** `tensor.py` → `Tensor.relu`

## Context

tanh is flat for large numbers, and then nothing comes back. So many networks use something simpler: negative numbers become 0.

## Your task

Return the array with 0 in place of each negative number. grad goes on where the number was above 0. Elsewhere, and also at exactly 0, it is 0.

## Not in this stage

- At 0 there are two slopes, one for each side. 0 is a choice, and PyTorch makes the same one.

## Example

```python
>>> x = Tensor([-2, 0, 3])
>>> x.relu().data
array([0., 0., 3.])
>>> x.relu().back(np.array([7., 7., 7.]))
(array([0., 0., 7.]),)
```

## Predict

> A neuron gives 0 for all your data. How much does it learn?

## Check

```bash
forja test autograd-from-scratch --stage 20
```

Next: `forja stage autograd-from-scratch 21`
