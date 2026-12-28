# Stage 13: Run to the end

**Edit:** `cpu.py` → `CPU.run`

## Context

A program can have a loop that never ends. Nobody can write a function that always finds that out beforehand. But you can lose patience.

## Your task

Step until self.halted is True. If the program has done `most` steps and has still not stopped, raise Fault.

## Example

```python
>>> cpu.run()
>>> cpu.halted
True
```

## Predict

> A program needs exactly `most` steps. Is that too many?

## Check

```bash
forja test compiler-and-vgpu --stage 13
```

Next: `forja stage compiler-and-vgpu 14`
