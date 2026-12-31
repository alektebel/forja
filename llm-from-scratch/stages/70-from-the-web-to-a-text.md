# Stage 70: From the web to a text

**Edit:** `refine.py` → `refine`

## Context

Now the whole way. The order matters: the judge should only see clean pages, and copies are cheaper to find among few pages.

## Your task

Tidy the pages and drop those that are None. Grade the clean ones, keep the best `share`, and drop copies. Take all lines of all pages, remove those near a test line, and return them joined with line breaks.

## Example

```python
>>> import corpus
>>> text = refine(web.pages()[:200], study(web.GRADED), 0.5, corpus.VAL_TEXT.splitlines())
>>> "cookies" in text, "buy the best" in text
(False, False)
```

## Predict

> Which step removes the most, and which one was the most expensive?

## Check

```bash
forja test llm-from-scratch --stage 70
```

Next: `forja stage llm-from-scratch 71`
