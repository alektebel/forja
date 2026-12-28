# Stage 34: From tree to code

**Edit:** `codegen.py` → `Generator.expression`

## Context

The machine can only calculate with two registers at a time. So the parts of a tree come first, each in its own register, and then the operation.

## Your task

Emit the code for `node` and return the name of the register with the result. A variable is already in the register with its name. A number is a constant. tid is TID, mem is LD, and the others are in OPS.

## Example

```python
>>> g.expression(("+", ("var", "x"), ("tid",)))
'%2'
>>> g.code
[('TID', '%1'), ('ADD', '%2', 'x', '%1')]
```

## Predict

> The tree is ten levels deep. Who remembers the results in the meantime?

## Check

```bash
forja test compiler-and-vgpu --stage 34
```

Next: `forja stage compiler-and-vgpu 35`
