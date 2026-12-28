# Stage 24: Minus one

**Edit:** `parse.py` → `Parser.unary`

## Context

-x is not a leaf, and it is no calculation with two sides either. But it is the same as 0 - x, and then the machine needs nothing new.

## Your task

If the next token is "-", go past it and return ("-", ("num", 0), operand). The operand may begin with another minus. Without a minus, return self.primary().

## Example

```python
>>> Parser("-x").unary()
('-', ('num', 0), ('var', 'x'))
```

## Predict

> What is the tree for --x?

## Check

```bash
forja test compiler-and-vgpu --stage 24
```

Next: `forja stage compiler-and-vgpu 25`
