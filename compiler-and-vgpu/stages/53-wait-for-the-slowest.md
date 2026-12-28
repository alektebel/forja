# Stage 53: Wait for the slowest

**Edit:** `gpu.py` → `GPU.again`

## Context

A loop runs 3 times in one lane and 20 times in another. The first is finished early. But it cannot go away alone.

## Your task

Lanes with 0 in register a leave the loop, so they are not active any more. Return self.pc + 1, or imm if no lane is left.

## Example

```python
>>> gpu.active, gpu.choose(1)
({0, 1, 2}, {2})
>>> gpu.again(Ins("WHILE", a=1, imm=9))
1
>>> gpu.active
{2}
```

## Predict

> Seven lanes need 1 round and one needs 100. In what share of all rounds, over the 8 lanes, is there work?

## Check

```bash
forja test compiler-and-vgpu --stage 53
```

Next: `forja stage compiler-and-vgpu 54`
