# Stage 51: The same line again

**Edit:** `clean.py` → `repeated_lines`

## Context

A page that says the same thing again and again teaches the model to repeat itself. Gopher measures it in characters, so that many short lines count less than one long one.

## Your task

Return the share of all characters that are in lines that came before in the same text. Every copy after the first counts. An empty text gives 0.

## Example

```python
>>> repeated_lines("abc\nx\nabc")
0.42857142857142855
```

## Predict

> Which counts more: a line of 100 characters that comes twice, or 10 lines of 5 that come twice?

## Check

```bash
forja test llm-from-scratch --stage 51
```

Next: `forja stage llm-from-scratch 52`
