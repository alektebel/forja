# Stage 117: Train on any loss

**Edit:** `experts.py` → `train_on`

## Context

MoE adds a term to the loss, MTP and the looped model have their own. So first, train() with the loss given as a function.

## Your task

As train(): Random(seed), new_state, `size` starts each step, batch, lr warmup(step, lr, 20). The step is apply(params, state, loss_of(params, x, y), that lr). Return the losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> len(train_on(p, cfg, list(range(11)) * 8, 2, lambda p, x, y: (p["norm"] * 1.0).sum()))
2
```

## Predict

> With the loss of train(), is there any difference left between the two?

## Check

```bash
forja test llm-from-scratch --stage 117
```

Next: `forja stage llm-from-scratch 118`
