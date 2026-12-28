# Stage 23: The smallest parts

**Edit:** `parse.py` → `Parser.primary`

## Context

Now tokens become a tree, because 2 * (y + 1) has parts inside parts. The ends of the tree are the simplest: a number, a variable, or something in ( ).

## Your task

Return ("num", 5) for a number, ("var", "x") for a name, ("tid",) for tid, self.memory() for mem, and what is inside for ( ), read with self.expression(). For anything else raise self.error("..."). Go past all you use. self.kind(), self.peek(), self.next() and self.expect() are given.

## Example

```python
>>> Parser("5").primary()
('num', 5)
>>> Parser("x").primary()
('var', 'x')
```

## Predict

> Why do the parentheses not appear in the tree?

## Check

```bash
forja test compiler-and-vgpu --stage 23
```

Next: `forja stage compiler-and-vgpu 24`
