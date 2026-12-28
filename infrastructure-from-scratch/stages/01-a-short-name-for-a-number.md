# Stage 1: A short name for a number

**Edit:** `links.py` → `encode`

## Context

A link shortener gives each address a number. Written with 62 characters instead of 10, the number becomes a short code.

## Your task

Return `number` in base 62 as text, using the digits in LETTERS. The most important digit comes first, as in normal numbers.

## Example

```python
>>> encode(61)
'Z'
>>> encode(62)
'10'
```

## Predict

> How many different texts of 3 characters can you write with these 62?

## Check

```bash
forja test infrastructure-from-scratch --stage 1
```

Next: `forja stage infrastructure-from-scratch 2`
