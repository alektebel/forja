# Stage 32: Work it out now

**Edit:** `tree.py` → `fold`

## Context

For 60 * 60 * x the machine would multiply 60 by 60 in every thread, a million times. The compiler can do it once.

## Your task

Return the same tree, but replace each operation on two numbers with its result, from the inside out. Use alu with OPS. Leave a division by 0 as it is.

## Not in this stage

- x * 1 and x + 0 could go too. So could 60 * x * 60, but then the order must change.

## Example

```python
>>> fold(("*", ("*", ("num", 60), ("num", 60)), ("var", "x")))
('*', ('num', 3600), ('var', 'x'))
```

## Predict

> Why must you use alu here, and not Python's own + and *?

## Check

```bash
forja test compiler-and-vgpu --stage 32
```

Next: `forja stage compiler-and-vgpu 33`
