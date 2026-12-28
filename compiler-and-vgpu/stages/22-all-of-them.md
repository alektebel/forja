# Stage 22: All of them

**Edit:** `lexer.py` → `tokens`

## Context

The last part of reading: the whole text becomes a list. From here on nobody looks at characters again.

## Your task

Return all tokens, each with its line, counted from 1. At the end add ("end", "", line) with the number of the last line.

## Example

```python
>>> tokens("x\n= 1")
[('name', 'x', 1), ('symbol', '=', 2), ('number', '1', 2), ('end', '', 2)]
```

## Predict

> What is the list for an empty text?

## Check

```bash
forja test compiler-and-vgpu --stage 22
```

Next: `forja stage compiler-and-vgpu 23`
