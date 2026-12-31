# Stage 58: Copies across the web

**Edit:** `copies.py` → `drop_copies`

## Context

Should a copy from last year count? FineWeb found that it should not: with one filter for all dumps, the old dumps lost 90% of their pages, and what was left trained worse than what was removed.

## Your task

Go through the pages. Give each one to fresh_lines, with one Bloom(100_000) for each dump if `forget`, else one for all. Keep page._replace(text=...) of each page that still has text.

## Example

```python
>>> page = web.Page("1", "a", "one two three four five six seven eight nine ten eleven twelve thirteen.")
>>> len(drop_copies([page, page])), len(drop_copies([page, page._replace(dump="2")]))
(1, 2)
```

## Predict

> A page is on the web for ten years, and each dump finds it. How often is it in the data with forget, and without?

## Check

```bash
forja test llm-from-scratch --stage 58
```

Next: `forja stage llm-from-scratch 59`
