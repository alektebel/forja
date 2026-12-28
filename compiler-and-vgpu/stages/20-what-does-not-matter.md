# Stage 20: What does not matter

**Edit:** `lexer.py` → `skip`

## Context

Now a real language: x = 2 * (y + 1); instead of ten lines of ADD. The compiler reads it character by character. Blanks and comments mean nothing to it.

## Your task

Return the first place from `at` on that is neither blank nor in a comment. A comment begins with // and goes to the end of the line. A new line is blank as well.

## Example

```python
>>> skip("  // hi\n  x", 0)
10
>>> skip("a / b", 2)
2
```

## Predict

> The comment is in the last line, and there is no new line after it. Where do you stop?

## Check

```bash
forja test compiler-and-vgpu --stage 20
```

Next: `forja stage compiler-and-vgpu 21`
