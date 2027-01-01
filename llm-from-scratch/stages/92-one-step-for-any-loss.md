# Stage 92: One step, for any loss

**Edit:** `tune.py` → `apply`

## Context

train_step computes its own loss. DPO and GRPO have other losses, so split the step from the loss: given any loss Tensor, do what train_step does after it.

## Your task

loss.backward(). Gradients of leaves(params), zeros where .grad is None; clip them at 1. state["t"] += 1. For each: adam, then decay(data, lr, 0.01) - lr * direction, and .grad = None. Return float(loss.data).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg); s = new_state(p)
>>> round(apply(p, s, (p["norm"] * 1.0).sum(), 0.1), 3), s["t"]
(8.0, 1)
```

## Predict

> A weight that the loss does not touch: what happens to it in this step?

## Check

```bash
forja test llm-from-scratch --stage 92
```

Next: `forja stage llm-from-scratch 93`
