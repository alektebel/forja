# Stage 24: One layer is ready

**Edit:** `copies.py` → `Reducer.ready`

## Context

The way back calls this after each layer. In PyTorch it is a hook: a function that is called when a gradient is ready.

## Your task

Keep the gradients of layer i in self.grads. Then see if a bucket can leave.

## Example

```python
>>> me = SimpleNamespace(start=lambda f, grads: print("off:", grads))
>>> reducer = Reducer(me, [[2, 1], [0]])
>>> reducer.ready(2, "g2"); reducer.ready(1, "g1")
off: ['g2', 'g1']
```

## Predict

> Which bucket leaves first in a model with 100 layers?

## Check

```bash
forja test distributed-training-from-scratch --stage 24
```

Next: `forja stage distributed-training-from-scratch 25`
