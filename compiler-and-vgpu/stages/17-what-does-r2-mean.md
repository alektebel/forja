# Stage 17: What does r2 mean?

**Edit:** `assembler.py` → `operand`

## Context

What follows LI in LI r2, 5 are its operands. r2 is a register and 5 is a number. In JMP top, top is a place.

## Your task

Fields d, a and b need a register: "r5" is 5. The field imm needs a label, or a number from SMALLEST to LARGEST. Everything else raises CompileError(line, message).

## Example

```python
>>> operand("r5", "d", {}, line=1)
5
>>> operand("top", "imm", {"top": 7}, line=1)
7
```

## Predict

> imm has 14 bits and can be negative. What would LI r1, 9000 do if nobody checked the size?

## Check

```bash
forja test compiler-and-vgpu --stage 17
```

Next: `forja stage compiler-and-vgpu 18`
