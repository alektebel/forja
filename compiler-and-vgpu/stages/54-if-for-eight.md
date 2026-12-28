# Stage 54: If for eight

**Edit:** `kernel.py` → `GpuGenerator.if_`

## Context

The compiler still emits JZ, and the GPU stops when its lanes disagree. The machine has SPLIT and ELSE for that. The compiler only has to use them.

## Your task

Emit code for the same if, with SPLIT, ELSE and JOIN. SPLIT can jump to the ELSE when no lane wants `then`, and ELSE can jump to the JOIN when nobody waited. All lanes must come to the ELSE and to the JOIN.

## Example

```python
>>> g.if_(("var", "x"), [], [])
>>> g.code
[('SPLIT', 'x', 'L1'), ('label', 'L1'), ('ELSE', 'L2'), ('label', 'L2'), ('JOIN',)]
```

## Predict

> There is no JMP after `then` any more. Why?

## Check

```bash
forja test compiler-and-vgpu --stage 54
```

Next: `forja stage compiler-and-vgpu 55`
