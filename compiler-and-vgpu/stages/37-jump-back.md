# Stage 37: Jump back

**Edit:** `codegen.py` → `Generator.while_`

## Context

A loop is an if that goes back to its beginning.

## Your task

Emit code that works out the condition, runs the body if it is not 0, and begins again. If it is 0, the code goes on after the loop. The instructions are the same as for an if.

## Example

```python
>>> g.while_(("var", "x"), [])
>>> g.code
[('label', 'L1'), ('JZ', 'x', 'L2'), ('JMP', 'L1'), ('label', 'L2')]
```

## Predict

> Why must the code of the condition come after the first label?

## Check

```bash
forja test compiler-and-vgpu --stage 37
```

Next: `forja stage compiler-and-vgpu 38`
