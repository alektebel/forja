# Stage 53: Keep it or not

**Edit:** `clean.py` → `tidy`

## Context

Now put the rules together, in the order in which FineWeb uses them. The thresholds are those of FineWeb and Gopher. Each of them was chosen by training small models, not by reading pages.

## Your task

Return None for a page with "{" (code). Otherwise drop its lines. None if fewer than 5 . ! or ? are left, if it is a list, if more than 0.1 of it is repeated lines, or more than 0.15 repeated groups of 5 words. Else the text.

## Example

```python
>>> tidy("Home\nleo has the kite.") is None
True
```

## Predict

> Why look for "{" before you drop lines, and the rest after?

## Check

```bash
forja test llm-from-scratch --stage 53
```

Next: `forja stage llm-from-scratch 54`
