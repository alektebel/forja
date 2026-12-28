# Stage 9: Memory

**Edit:** `cpu.py` → `Thread.access`

## Context

Eight numbers are not much. The memory is a list that all threads share. Each thread also has slots of its own, where it can put things away.

## Your task

LD reads memory[register a] into register d. ST writes register b to memory[register a]. GET reads self.slots[imm] into d, and PUT writes register a to self.slots[imm]. If LD or ST has an address outside the memory, raise Fault.

## Example

```python
>>> t.registers[1] = 3
>>> t.access(Ins("LD", d=0, a=1), memory=[10, 20, 30, 40])
>>> t.registers[0]
40
```

## Predict

> In Python, memory[-1] is the last number. What should the machine do?

## Check

```bash
forja test compiler-and-vgpu --stage 9
```

Next: `forja stage compiler-and-vgpu 10`
