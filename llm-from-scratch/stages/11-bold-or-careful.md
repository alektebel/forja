# Stage 11: Bold or careful

**Edit:** `sampling.py` → `apply_temperature`

## Context

Greedy text repeats itself. Temperature controls how much chance is allowed: below 1 the favourite gets stronger, above 1 the rest catch up.

## Your task

Return every score divided by temperature. Raise ValueError if temperature is 0 or less.

## Example

```python
>>> apply_temperature([2.0, 1.0], 0.5)
[4.0, 2.0]
```

## Predict

> The scores are [2.0, 1.0]. What are they at temperature 0.5, and what are they at 2.0?

## Check

```bash
forja test llm-from-scratch --stage 11
```

Next: `forja stage llm-from-scratch 12`
