# Stage 22: Name every rule a page breaks

**Edit:** `quality.py` → `quality_reasons`

## Context

A filter you can audit names the rule that rejected each document, so you can count what every rule removes.

## Your task

In quality.py, write quality_reasons(text): every broken rule in REASONS order, using the provided thresholds with inclusive bounds.

## Example edit

```python
reasons.append("too-short")
```

## Predict

> Does a page whose mean word length is exactly 3 pass?

## Check

```bash
forja test data-curation-from-scratch --stage 22
```

Next: `forja stage data-curation-from-scratch 23`
