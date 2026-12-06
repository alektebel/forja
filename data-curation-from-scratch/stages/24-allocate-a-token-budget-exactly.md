# Stage 24: Allocate a token budget exactly

**Edit:** `mixture.py` → `allocate`

## Context

Rounding each domain's share separately can miss the budget. Largest remainder floors every share and gives the leftover tokens to the largest fractional parts.

## Your task

In mixture.py, write allocate(weights, budget): integer tokens per domain summing exactly to budget; ties by domain name.

## Example edit

```python
order = sorted(exact, key=lambda d: (-(exact[d] - out[d]), d))
```

## Predict

> Split 100 tokens equally over 3 domains: who gets the extra token?

## Check

```bash
forja test data-curation-from-scratch --stage 24
```

Next: `forja stage data-curation-from-scratch 25`
