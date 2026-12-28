# Stage 40: Which way is better?

**Edit:** `train.py` → `gradients`

## Context

Everything meets here: the model predicts, the loss says how wrong it was, and the gradients say how each weight should change.

## Your task

Set every weight's grad to None, compute the loss of the model on x and y, and call loss.backward(). Return the loss as a float and a list with every weight's grad, in the order of leaves(params).

## Example

```python
>>> loss, grads = gradients(params, cfg, x, y)
>>> len(grads) == len(leaves(params))
True
```

## Predict

> backward() adds to .grad. What do you get on the second call if you never clear it?

## Check

```bash
forja test llm-from-scratch --stage 40
```

Next: `forja stage llm-from-scratch 41`
