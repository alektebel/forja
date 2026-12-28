# Stage 55: While for eight

**Edit:** `kernel.py` → `GpuGenerator.while_`

## Context

The loop has the same trouble. ENTER remembers who begins it, WHILE sends lanes out, and JOIN brings all back.

## Your task

Emit code for the same loop. ENTER comes once, before it. WHILE takes the place of JZ, and jumps to the end when no lane is left. JOIN comes once, after the loop.

## Example

```python
>>> g.while_(("var", "x"), [])
>>> g.code
[('ENTER',), ('label', 'L1'), ('WHILE', 'x', 'L2'), ('JMP', 'L1'), ('label', 'L2'), ('JOIN',)]
```

## Predict

> ENTER adds an entry to the stack, and JOIN takes one away. What if ENTER came after the label?

## Check

```bash
forja test compiler-and-vgpu --stage 55
```

Next: `forja stage compiler-and-vgpu 56`
