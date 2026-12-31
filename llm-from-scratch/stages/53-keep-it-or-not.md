# Stage 53: Keep it or not

**Edit:** `clean.py` → `tidy`

## Context

Now put the rules together. The numbers are those of FineWeb's code (datatrove). Its own new rule, the 0.1 of repeated lines, FineWeb chose by training small models, not by reading pages.

## Your task

Return None for a page with "{" (code). Otherwise drop its lines, and judge what is left: None if it has fewer than 5 of the characters . ! ?, if it is a list, if more than 0.1 of it is repeated lines, or more than 0.15 repeated groups of 5 words. Else the text.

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
