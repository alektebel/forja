# Stage 27: A list in braces

**Edit:** `parse.py` → `Parser.block`

## Context

if and while control a whole group of statements. Braces hold the group together. Inside there can be another if, with its own braces.

## Your task

Read {, then statements with self.statement(), then }. Return the statements as a list. If the text ends before the }, raise self.error("...").

## Example

```python
>>> Parser("{ x = 1; y = 2; }").block()
[('set', 'x', ('num', 1)), ('set', 'y', ('num', 2))]
```

## Predict

> The last } is missing. In which line do you see that: where the { is, or at the end?

## Check

```bash
forja test compiler-and-vgpu --stage 27
```

Next: `forja stage compiler-and-vgpu 28`
