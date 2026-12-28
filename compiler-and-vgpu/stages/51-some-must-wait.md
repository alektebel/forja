# Stage 51: Some must wait

**Edit:** `gpu.py` → `GPU.split`

## Context

if (tid < 4): the first four lanes want to go in, and the others do not. The solution is a little sad. All go in together, but some are switched off, and wait for the else.

## Your task

self.stack is a list with one entry for each if or loop that is open. Append (self.active, those with 0 in register a) to it. Only the others stay active. Return self.pc + 1, or imm if none is active now.

## Example

```python
>>> gpu.active, gpu.choose(1)
({0, 1, 2}, {0, 2})
>>> gpu.split(Ins("SPLIT", a=1, imm=9))
1
>>> gpu.active, gpu.stack
({0, 2}, [({0, 1, 2}, {1})])
```

## Predict

> All lanes agree that the condition is 0. How much time does the `then` part cost?

## Check

```bash
forja test compiler-and-vgpu --stage 51
```

Next: `forja stage compiler-and-vgpu 52`
