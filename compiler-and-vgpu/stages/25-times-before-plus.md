# Stage 25: Times before plus

**Edit:** `parse.py` → `Parser.binary`

## Context

1 + 2 * 3 is 7 and not 9. And 9 - 3 - 2 is 4 and not 8. One function can get both right. LEVELS lists the operators, and those in the last level come first.

## Your task

Read an operand with self.binary(level + 1). While the next token is in LEVELS[level], go past it, read another operand, and put (operator, left, right) in place of left. After the last level, return self.unary().

## Example

```python
>>> Parser("1 + 2 * 3").binary(0)
('+', ('num', 1), ('*', ('num', 2), ('num', 3)))
```

## Predict

> In the tree of 9 - 3 - 2, which minus is at the top?

## Check

```bash
forja test compiler-and-vgpu --stage 25
```

Next: `forja stage compiler-and-vgpu 26`
