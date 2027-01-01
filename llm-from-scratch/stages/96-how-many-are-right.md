# Stage 96: How many are right?

**Edit:** `tune.py` → `accuracy`

## Context

An answer is right only if it is exactly the right tokens, the full stop included.

## Your task

Return the share of (prompt, answer) pairs where reply(params, cfg, prompt, stop) equals answer.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> 0 <= accuracy(init_params(cfg), cfg, [([1], [2])], 2) <= 1
True
```

## Predict

> The model says '7' without a full stop. Right or wrong, and should it be?

## Check

```bash
forja test llm-from-scratch --stage 96
```

Next: `forja stage llm-from-scratch 97`
