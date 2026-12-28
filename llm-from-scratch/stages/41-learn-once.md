# Stage 41: Learn once

**Edit:** `train.py` → `train_step`

## Context

Each gradient points to where the loss grows. So move every weight a little the other way, which is why you subtract.

## Your task

Get the loss and gradients, clip at 1.0 and add 1 to state['t']. For each name and weight in leaves(params), call adam with state['m'][name], state['v'][name] and state['t'], and store the new m and v. The weight's new .data is decay(data, lr, 0.01) minus lr * direction. Return the loss.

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
