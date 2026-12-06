# Stage 23: Token share per domain

**Edit:** `mixture.py` → `token_shares`

## Context

A mixture says how much of each domain the model sees. Start from the natural share of tokens per domain.

## Your task

In mixture.py, write token_shares(docs): {domain: Fraction of all tokens}. Raise ValueError when there are no tokens.

## Example edit

```python
return {domain: Fraction(n, whole) for domain, n in totals.items()}
```

## Predict

> Does a domain with 0 tokens appear in the result?

## Check

```bash
forja test data-curation-from-scratch --stage 23
```

Next: `forja stage data-curation-from-scratch 24`
