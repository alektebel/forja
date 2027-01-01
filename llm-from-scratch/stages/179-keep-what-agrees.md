# Stage 179: Keep what agrees

**Edit:** `speculate.py` → `accept`

## Context

Where the draft and the big model agree, the guess is what the big model would have written. At the first difference, the big model's token is the right one and the rest is lost.

## Your task

Return the guesses up to (not including) the first that differs from checked at the same place, then checked's token at that place. If all agree, all guesses and checked's last token.

## Example

```python
>>> accept([5, 6, 7], [5, 9, 7, 8])
[5, 9]
```

## Predict

> Every call adds at least one token. How many at most?

## Check

```bash
forja test llm-from-scratch --stage 179
```

Next: `forja stage llm-from-scratch 180`
