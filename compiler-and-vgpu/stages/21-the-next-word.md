# Stage 21: The next word

**Edit:** `lexer.py` → `next_token`

## Context

A compiler does not think in letters. It wants to know: here is a name, here is a number, here is <=.

## Your task

Return (kind, text, line) for the token at `at`. read_word(text, at) is given. Digits are a "number". A word in KEYWORDS is a "key", any other is a "name". For a "symbol" take the first in SYMBOLS that fits. A word like 2x, or anything else, raises CompileError.

## Example

```python
>>> next_token("x <= 10", 2, line=1)
('symbol', '<=', 1)
>>> next_token("iffy = 1", 0, line=1)
('name', 'iffy', 1)
```

## Predict

> Why does <= stand before < in SYMBOLS?

## Check

```bash
forja test compiler-and-vgpu --stage 21
```

Next: `forja stage compiler-and-vgpu 22`
