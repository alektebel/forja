# Stage 94: Fine-tuning

**Edit:** `tune.py` → `sft`

## Context

The loop of train, with pairs in place of windows: draw, make a batch, the masked loss, apply.

## Your task

rng = Random(seed), state = new_state(params). Each step: `size` pairs by rng.choice, batch_of, masked_loss(forward(params, cfg, x), y, m), apply with lr. Return the list of losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> len(sft(p, cfg, [([1, 2], [3, 4])], 3, size=2))
3
```

## Predict

> After 400 steps, the model gets about half of the 100 sums right. Has it learned to add?

## Check

```bash
forja test llm-from-scratch --stage 94
```

Next: `forja stage llm-from-scratch 95`
