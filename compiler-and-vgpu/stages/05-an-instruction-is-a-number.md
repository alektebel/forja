# Stage 5: An instruction is a number

**Edit:** `bits.py` → `encode`

## Context

Now a whole instruction becomes one 32-bit number, which is called a word. isa.py holds the plan: LAYOUT says where each field is, FIELDS which fields an operation uses, and CODES its number.

## Your task

Return the word for `ins`: the number of the operation in the field "op", and each field that the operation uses in its place.

## Example

```python
>>> encode(Ins("LI", d=2, imm=5))       # LI has number 1
75497477
>>> 1 * 2**26 + 2 * 2**22 + 5
75497477
```

## Predict

> Two different instructions give the same word. Could the machine tell them apart?

## Check

```bash
forja test compiler-and-vgpu --stage 5
```

Next: `forja stage compiler-and-vgpu 6`
