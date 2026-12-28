# Stage 49: Eight at once

**Edit:** `gpu.py` → `GPU.work`

## Context

The picture took 600000 steps, because the CPU reads every instruction again for every point. A GPU reads it once, and eight threads do it together. They are called lanes.

## Your task

Let each lane in self.active do the instruction with self.memory, in the order of their numbers. Then add 1 to self.issued, and the number of active lanes to self.worked.

## Example

```python
>>> gpu.active, gpu.issued, gpu.worked
({0, 1, 2}, 0, 0)
>>> gpu.work(Ins("TID", d=1))
>>> gpu.issued, gpu.worked
(1, 3)
```

## Predict

> Eight lanes do LD. How many instructions does the GPU read, and how many numbers from the memory?

## Check

```bash
forja test compiler-and-vgpu --stage 49
```

Next: `forja stage compiler-and-vgpu 50`
