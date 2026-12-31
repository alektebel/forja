# Stage 57: Lines that came before

**Edit:** `copies.py` → `fresh_lines`

## Context

DCLM removes copied lines with one pass and one filter: a line whose groups of words were mostly seen before is a copy. Its groups are not remembered, but those of every new line are.

## Your task

For each line: make its groups of n words (tuples). If there are some, and more than `limit` of them are in `seen`, drop the line. Otherwise add all its groups to `seen` and keep it. Return the kept lines, joined with line breaks.

## Example

```python
>>> seen = set()
>>> fresh_lines("a b c d\nx y", seen, n=3), fresh_lines("a b c d\nnew", seen, n=3)
('a b c d\nx y', 'new')
```

## Predict

> Why look up all groups of a line first, and add them only after that?

## Check

```bash
forja test llm-from-scratch --stage 57
```

Next: `forja stage llm-from-scratch 58`
