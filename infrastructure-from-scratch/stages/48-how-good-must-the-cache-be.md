# Stage 48: How good must the cache be?

**Edit:** `service.py` → `hits_needed`

## Context

Your database can do 200 reads a second, and visitors ask for 1000. The cache has to answer the rest. That number tells you if the plan works at all.

## Your task

Return the share of reads that the cache must answer, from 0 to 1, so that at most database_rate reads per second are left. If the database can do it all alone, return 0.

## Example

```python
>>> hits_needed(rate=1000, database_rate=250)
0.75
```

## Predict

> The cache answers 95% and falls to 90%. How much more work does the database get?

## Check

```bash
forja test infrastructure-from-scratch --stage 48
```

Next: `forja stage infrastructure-from-scratch 49`
