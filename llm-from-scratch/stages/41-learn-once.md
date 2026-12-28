# Stage 41: Learn once

**Edit:** `train.py` → `train_step`

## Context

You know which way to move each weight. Now move them all.

## Your task

Get the loss and gradients, clip them at 1.0 and add 1 to state['t']. Then give each weight new .data: decay(data, lr, 0.01) minus lr times its adam direction. Return the loss.

## Example

```python
>>> train_step(params, cfg, state, x, y, 0.01)
2.4...
```

## Predict

> Should the loss be lower if you run this twice on the same x and y?

## Check

```bash
forja test llm-from-scratch --stage 41
```

Next: `forja stage llm-from-scratch 42`
