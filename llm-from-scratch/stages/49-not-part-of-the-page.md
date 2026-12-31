# Stage 49: Not part of the page

**Edit:** `clean.py` → `drop_lines`

## Context

Your GPT learned from a clean, made-up text. Real models learn from the web: `python3 web.py` shows a small one. C4's rules, as FineWeb's code writes them: lines like 'Log in' or a cookie note belong to the website, not to the page.

## Your task

Return the text without its lines that have fewer than 3 words, or that contain one of the phrases in clean.NOTES (web.py has another list: not that one). Ignore the case of the letters. Keep the other lines in order, joined with a line break.

## Example

```python
>>> drop_lines("Home\nWe use cookies here.\nmia has the red kite.")
'mia has the red kite.'
```

## Predict

> A line says: 'my javascript book is great.' What happens to it, and is that good?

## Check

```bash
forja test llm-from-scratch --stage 49
```

Next: `forja stage llm-from-scratch 50`
