# Stage 50: Only one way

**Edit:** `gpu.py` → `GPU.branch`

## Context

All lanes share one pc. That is the trick, and also the problem: if one lane wants to jump and another does not, there is no right answer.

## Your task

For a JZ, return the next pc: imm if register a is 0 in all active lanes, self.pc + 1 if it is 0 in none. If they disagree, raise Fault. self.choose(register) returns the active lanes that do not have 0.

## Example

```python
>>> gpu.pc, gpu.active, gpu.choose(1)
(4, {0, 1}, {0, 1})
>>> gpu.branch(Ins("JZ", a=1, imm=9))
5
```

## Predict

> A lane that is not active has another value there. Does it matter?

## Check

```bash
forja test compiler-and-vgpu --stage 50
```

Next: `forja stage compiler-and-vgpu 51`
