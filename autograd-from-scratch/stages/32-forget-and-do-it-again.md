# Stage 32: Forget, and do it again

**Edit:** `layers.py` → `checkpoint`

## Context

You can save this memory. Keep only what goes into a layer, and forget what happened inside. When the walk comes back to it, calculate the layer again. It costs time, and large models are trained like this.

## Your task

Calculate f(*inputs) with detached inputs, and return a Tensor with its data, `inputs` and a `back`. There, make new detached copies, calculate f again, and start backward from the sum of its result * grad. Return the grads of the copies.

## Not in this stage

- f may use only its inputs. The grads of any other Tensor would be wrong, and nobody tells you.

## Example

```python
>>> x = Tensor([1.0, 2.0])
>>> y = checkpoint(lambda t: (t * t).exp() * t, x)
>>> y.inputs == (x,), memory(y)
(True, 2)
```

## Predict

> The model has 10 layers, and each becomes a checkpoint. How often is each layer calculated in one step?

## Check

```bash
forja test autograd-from-scratch --stage 32
```

You finished the course.
