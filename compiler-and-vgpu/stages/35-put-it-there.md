# Stage 35: Put it there

**Edit:** `codegen.py` → `Generator.assignment`

## Context

The value is in some register. Now it has to go where the program wants it.

## Your task

For "set", emit MOV from the register of the value to the variable. For "store", emit ST with the address first and then the value.

## Example

```python
>>> g.assignment("set", "x", ("num", 5))
>>> g.code
[('LI', '%1', 5), ('MOV', 'x', '%1')]
```

## Predict

> x = y; has no calculation. Which code comes out?

## Check

```bash
forja test compiler-and-vgpu --stage 35
```

Next: `forja stage compiler-and-vgpu 36`
