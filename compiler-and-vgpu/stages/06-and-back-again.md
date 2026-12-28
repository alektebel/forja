# Stage 6: And back again

**Edit:** `bits.py` → `decode`

## Context

The machine reads a word and must know what to do. But a wrong jump could land on anything, also on a word that is no instruction.

## Your task

Return the Ins in `word`: its operation, and the fields that this operation uses. Only imm is signed. Raise Fault if no operation has that number.

## Example

```python
>>> decode(75497477)
Ins(op='LI', d=2, a=0, b=0, imm=5)
```

## Predict

> There are 6 bits for the operation, and isa.py has 22 operations. How many numbers of operations are nonsense?

## Check

```bash
forja test compiler-and-vgpu --stage 6
```

Next: `forja stage compiler-and-vgpu 7`
