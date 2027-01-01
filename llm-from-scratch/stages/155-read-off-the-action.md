# Stage 155: Read off the action

**Edit:** `decision.py` → `choose`

## Context

The next token after (return, state) should be an action. Compare only the two action tokens.

## Your task

scores = next_logits(params, cfg, ids). Return 1 if scores[ACTION + 1] > scores[ACTION], else 0.

## Example

```python
>>> cfg = Config(vocab=21, width=8, heads=2, layers=1)
>>> choose(init_params(cfg), cfg, [5, 13]) in (0, 1)
True
```

## Predict

> The best token overall is a state token. Why ignore it?

## Check

```bash
forja test llm-from-scratch --stage 155
```

Next: `forja stage llm-from-scratch 156`
