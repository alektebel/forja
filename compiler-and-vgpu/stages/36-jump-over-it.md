# Stage 36: Jump over it

**Edit:** `codegen.py` → `Generator.if_`

## Context

The machine has no if. It has JZ, which jumps when something is 0. That is enough: jump over what should not happen.

## Your task

Emit code that runs `then` if the condition is not 0, and `other` if it is. You need the condition, one JZ, one JMP and two labels. self.new("L") makes a label, and self.emit("label", name) sets it.

## Example

```python
>>> g.if_(("var", "x"), [], [])
>>> g.code
[('JZ', 'x', 'L1'), ('JMP', 'L2'), ('label', 'L1'), ('label', 'L2')]
```

## Predict

> What happens if you forget the JMP?

## Check

```bash
forja test compiler-and-vgpu --stage 36
```

Next: `forja stage compiler-and-vgpu 37`
