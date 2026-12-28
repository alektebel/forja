# Stage 52: Now the others

**Edit:** `gpu.py` → `GPU.other`

## Context

The first group is through. Now it switches off, and the lanes that waited do their part. At the end, JOIN brings everybody back.

## Your task

The lanes that wait are in the last entry of self.stack. Make them active, and leave the entry there for JOIN. Return self.pc + 1, or imm if nobody waited.

## Example

```python
>>> gpu.active, gpu.stack
({0, 2}, [({0, 1, 2}, {1})])
>>> gpu.other(Ins("ELSE", imm=12))
1
>>> gpu.active
{1}
```

## Predict

> then has 10 instructions and else has 10. How many does the GPU read, without SPLIT, ELSE and JOIN, if the lanes disagree?

## Check

```bash
forja test compiler-and-vgpu --stage 52
```

Next: `forja stage compiler-and-vgpu 53`
