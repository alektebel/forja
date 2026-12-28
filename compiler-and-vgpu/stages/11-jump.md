# Stage 11: Jump

**Edit:** `cpu.py` → `CPU.next_pc`

## Context

Until now a program can only go down. A jump lets it go elsewhere: back for a loop, forward for an if.

## Your task

Return the number of the instruction after `ins`. JMP goes to imm. JZ goes to imm if register a holds 0. In all other cases it is the next one.

## Example

```python
>>> cpu.pc = 4
>>> cpu.next_pc(Ins("JMP", imm=1)), cpu.next_pc(Ins("LI", d=1, imm=1))
(1, 5)
```

## Predict

> How do you build a loop with only JMP and JZ?

## Check

```bash
forja test compiler-and-vgpu --stage 11
```

Next: `forja stage compiler-and-vgpu 12`
