# Stage 154: Train on episodes

**Edit:** `decision.py` → `train_dt`

## Context

The same loop as sft, with (ids, mask) in place of (prompt, answer).

## Your task

rng, state as in sft. Each step: `size` examples by rng.choice, shift each, pad, masked_loss of forward, apply. Return the losses.

## Example

```python
>>> cfg = Config(vocab=21, width=8, heads=2, layers=1)
>>> len(train_dt(init_params(cfg), cfg, [example([0], [1], [-1])], 2, size=1))
2
```

## Predict

> The data comes from walkers who mostly wander. Can the model learn to do better than them?

## Check

```bash
forja test llm-from-scratch --stage 154
```

Next: `forja stage llm-from-scratch 155`
