# Stage 47: In and out

**Edit:** `registers.py` → `rewrite`

## Context

The names in slots are not in a register, but ADD can only use registers. So they come in for a moment, and go out again. That is what r6 and r7 are for.

## Your task

Return a list: the instruction with the places instead of names. If the place of a or b is a slot, put a GET before: a into r6, b into r7. If the place of d is a slot, write to r6 and put a PUT after. A label stays as it is.

## Example

```python
>>> rewrite(("ADD", "x", "x", "y"), {"x": 0, "y": "r2"})
[('GET', 'r6', 0), ('ADD', 'r6', 'r6', 'r2'), ('PUT', 'r6', 0)]
```

## Predict

> How many instructions does ADD become when all three names are in slots?

## Check

```bash
forja test compiler-and-vgpu --stage 47
```

Next: `forja stage compiler-and-vgpu 48`
