# Stage 21: Repeated lines

**Edit:** `quality.py` → `repeated_line_fraction`

## Context

Spam and navigation menus repeat the same line many times. Measure the fraction of lines that repeat an earlier one.

## Your task

In quality.py, write repeated_line_fraction(text): over non-empty stripped lines, (lines - distinct lines) / lines.

## Example edit

```python
Fraction(len(lines) - len(set(lines)), len(lines))
```

## Predict

> In 'a, b, a, a', how many lines repeat an earlier line?

## Check

```bash
forja test data-curation-from-scratch --stage 21
```

Next: `forja stage data-curation-from-scratch 22`
