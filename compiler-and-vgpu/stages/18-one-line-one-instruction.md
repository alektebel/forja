# Stage 18: One line, one instruction

**Edit:** `assembler.py` → `build`

## Context

Now all parts of a line. Most mistakes happen here: a wrong name, or one operand too few. A good message saves an hour.

## Your task

Return the Ins for `parts`, with operand for each field in FIELDS. If the operation does not exist, or the number of operands is wrong, raise CompileError(line, message).

## Example

```python
>>> build(["LI", "r1", "5"], {}, line=1)
Ins(op='LI', d=1, a=0, b=0, imm=5)
```

## Predict

> Look at ST in isa.py. In ST r1, r2, which one is the address?

## Check

```bash
forja test compiler-and-vgpu --stage 18
```

Next: `forja stage compiler-and-vgpu 19`
