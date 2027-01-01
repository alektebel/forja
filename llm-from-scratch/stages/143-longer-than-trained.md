# Stage 143: Longer than trained

**Edit:** `positions.py` → `loss_at`

## Context

Train at 48 tokens, test at 48 and at 96. Then you see which ways carry over to length they never saw.

## Your task

As evaluate: windows of `length` side by side, forward_as with kind, cross_entropy. Return a float.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> loss_at(weights(cfg), cfg, list(range(11)) * 4, "none", 8) > 0
True
```

## Predict

> Rope was best at 48 tokens. Will it still be at 96?

## Check

```bash
forja test llm-from-scratch --stage 143
```

Next: `forja stage llm-from-scratch 144`
