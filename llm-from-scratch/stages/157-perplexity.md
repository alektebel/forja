# Stage 157: Perplexity

**Edit:** `perplexity.py` → `perplexity`

## Context

A loss of 0.58 is hard to picture. e to its power is: the model is as unsure as if it chose among that many equally likely tokens. Papers report it next to the loss.

## Your task

Return e to the power of evaluate()'s loss on `ids`, in windows of `length` tokens.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> 10 < perplexity(init_params(cfg), cfg, list(range(11)) * 4, 8) < 13
True
```

## Predict

> A model that knows nothing gives every one of 320 tokens the same chance. What is its perplexity?

## Check

```bash
forja test llm-from-scratch --stage 157
```

Next: `forja stage llm-from-scratch 158`
