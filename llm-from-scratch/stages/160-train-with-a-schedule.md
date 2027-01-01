# Stage 160: Train with a schedule

**Edit:** `schedule.py` → `train_scheduled`

## Context

Now try them. The same loop as train(), but the rate of each step comes from a schedule you pass in.

## Your task

As train(): Random(seed), one new_state, `size` random starts per step, batch, train_step. The rate of step s (counted from 1) is schedule(s, lr, steps). Return the losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(train_scheduled(init_params(cfg), cfg, list(range(11)) * 8, 3, wsd))
3
```

## Predict

> With lr 0.01, does the cosine beat the constant rate after 600 steps? And with lr 0.03?

## Check

```bash
forja test llm-from-scratch --stage 160
```

Next: `forja stage llm-from-scratch 161`
