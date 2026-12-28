# Stage 26: Check again

**Edit:** `tensor.py` → `worst_gap`

## Context

You have written ten ways back. One minus too few, and the GPT learns badly without telling you. So check them like before.

## Your task

`f` takes a list of Tensors and returns one with a single number. Get the grads for `arrays` with backward. Then find each slope by moving one number by `step` to both sides. Return the largest difference, or nan if there is a nan. Do not change `arrays`.

## Not in this stage

- max(1.0, nan) is 1.0, so a nan would go unnoticed. np.maximum(1.0, nan) is nan.

## Example

```python
>>> bool(worst_gap(lambda t: (t[0] * t[0]).sum(), [np.array([1.0, 2.0])]) < 1e-8)
True
```

## Predict

> You write abs in place of relu, with the correct way back for abs. Does worst_gap find the mistake?

## Check

```bash
forja test autograd-from-scratch --stage 26
```

Next: `forja stage autograd-from-scratch 27`
