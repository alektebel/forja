# Stage 7: The part that calculates

**Edit:** `cpu.py` → `alu`

## Context

Every processor has a part that takes two numbers and gives one: the ALU. It knows seven operations, and nothing else.

## Your task

Return the result of `op` for a and b, wrapped to 32 bits: ADD, SUB, MUL, DIV, MOD, LT (1 if a < b, else 0) or EQ. MOD is what DIV leaves over: a - b * divide(a, b). DIV and MOD by 0 raise Fault.

## Example

```python
>>> alu("MOD", -7, 2)
-1
>>> alu("LT", 3, 5)
1
```

## Predict

> What is -7 % 5 in Python, and what is it here?

## Check

```bash
forja test compiler-and-vgpu --stage 7
```

Next: `forja stage compiler-and-vgpu 8`
