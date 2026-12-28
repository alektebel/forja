# Stage 12: One step

**Edit:** `cpu.py` → `CPU.step`

## Context

You have all the parts. A processor does nothing but this, billions of times each second: fetch, do, go on.

## Your task

Fetch the instruction and add 1 to self.steps. HALT sets self.halted to True. JMP and JZ have nothing to do. All others go to self.thread.do with self.memory. At the end, set self.pc to the next instruction.

## Example

```python
>>> cpu.step()
>>> cpu.pc, cpu.steps
(1, 1)
```

## Predict

> What if you added 1 to self.pc first, and then asked next_pc?

## Check

```bash
forja test compiler-and-vgpu --stage 12
```

Next: `forja stage compiler-and-vgpu 13`
