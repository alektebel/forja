# Stage 38: Begin and end

**Edit:** `codegen.py` → `generate`

## Context

In this language a variable is 0 until you give it a value. But a register may still hold something from another name.

## Your task

For each name in variables(program), emit LI with 0. Then emit all statements and HALT. Return generator.code.

## Example

```python
>>> generate([("set", "x", ("num", 5))], Generator())
[('LI', 'x', 0), ('LI', '%1', 5), ('MOV', 'x', '%1'), ('HALT',)]
```

## Predict

> What would the machine do without the HALT?

## Check

```bash
forja test compiler-and-vgpu --stage 38
```

Next: `forja stage compiler-and-vgpu 39`
