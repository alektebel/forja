# Stage 70: From the web to a text

**Edit:** `refine.py` → `refine`

## Context

Now the whole way, in the order of FineWeb and DCLM: rules, then copies, then the judge. The judge sees only clean pages, each once, so `share` is a share of different pages.

## Your task

Tidy the pages and drop those that are None. Drop copies (with the default forget). Grade what is left and keep the best `share`. Take all lines of all pages, remove those near a test line, and return them joined with line breaks.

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
