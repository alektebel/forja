# Stage 4: Read a field

**Edit:** `bits.py` → `take`

## Context

The machine finds a word and needs the parts back. A field with -1 in it holds only ones, the same as the largest positive number. So somebody must say which one is meant.

## Your task

Return the value in the field that has `bits` bits and begins at bit `low`. If `signed` is true, the upper half of the possible values stands for negative numbers.

## Example

```python
>>> take(0b11110000, low=4, bits=4)
15
>>> take(0b11110000, low=4, bits=4, signed=True)
-1
```

## Predict

> A signed field has 4 bits. Which numbers fit in it?

## Check

```bash
forja test compiler-and-vgpu --stage 4
```

Next: `forja stage compiler-and-vgpu 5`
