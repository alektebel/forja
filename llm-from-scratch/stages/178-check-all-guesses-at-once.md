# Stage 178: Check all guesses at once

**Edit:** `speculate.py` → `verify`

## Context

One forward on ids and the k guesses gives scores after every prefix. So one call of the big model says what it would have written after each guess.

## Your task

Run forward once on [ids + proposed]. Return the greedy choice (argmax) after each of the last len(proposed) + 1 prefixes: from the position of the last token of ids to the end, as ints.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(verify(init_params(cfg), cfg, [1, 2], [3, 4]))
3
```

## Predict

> Why one more choice than there are guesses?

## Check

```bash
forja test llm-from-scratch --stage 178
```

Next: `forja stage llm-from-scratch 179`
