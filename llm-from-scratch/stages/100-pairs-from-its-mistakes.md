# Stage 100: Pairs from its mistakes

**Edit:** `prefer.py` → `wrong_pairs`

## Context

Preferences need two answers. A program knows the right sum, so take the model's own wrong answer as the rejected one.

## Your task

For each (prompt, answer): said = reply(params, cfg, prompt, stop). If said is not the answer, keep (prompt, answer, said). Return them in order.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> all(len(t) == 3 for t in wrong_pairs(init_params(cfg), cfg, [([1], [2, 3])], 3))
True
```

## Predict

> The pairs only contain sums the model gets wrong. What could happen to the ones it gets right?

## Check

```bash
forja test llm-from-scratch --stage 100
```

Next: `forja stage llm-from-scratch 101`
