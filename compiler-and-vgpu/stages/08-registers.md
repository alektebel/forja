# Stage 8: Registers

**Edit:** `cpu.py` → `Thread.compute`

## Context

A thread is one run of a program. It has eight registers to work with, and a number of its own, tid. Later many threads will run the same program.

## Your task

Do one instruction by changing self.registers. LI puts imm into register d, MOV copies register a to d, TID puts self.tid into d. All others put the result of alu for registers a and b into d.

## Example

```python
>>> t.registers
[0, 6, 7, 0, 0, 0, 0, 0]
>>> t.compute(Ins("MUL", d=0, a=1, b=2))
>>> t.registers[0]
42
```

## Predict

> ins.a is 2. Is that the number to calculate with?

## Check

```bash
forja test compiler-and-vgpu --stage 8
```

Next: `forja stage compiler-and-vgpu 9`
