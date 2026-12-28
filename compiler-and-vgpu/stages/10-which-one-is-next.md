# Stage 10: Which one is next?

**Edit:** `cpu.py` → `CPU.fetch`

## Context

The program is a list of words. The machine keeps the number of the next one in self.pc, the program counter.

## Your task

Return the instruction at self.pc, decoded. If the program has no word with that number, raise Fault.

## Example

```python
>>> CPU([encode(Ins("HALT"))], memory=[]).fetch()
Ins(op='HALT', d=0, a=0, b=0, imm=0)
```

## Predict

> A program forgets its HALT. What happens after the last instruction?

## Check

```bash
forja test compiler-and-vgpu --stage 10
```

Next: `forja stage compiler-and-vgpu 11`
