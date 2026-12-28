# Stage 30: The whole program

**Edit:** `parse.py` → `parse`

## Context

All that is missing is the beginning. Then text goes in at one end, and a tree comes out at the other.

## Your task

Make a Parser for the text, and return the list of all its statements up to the end.

## Example

```python
>>> parse("x = 1; x = x + 1;")
[('set', 'x', ('num', 1)), ('set', 'x', ('+', ('var', 'x'), ('num', 1)))]
```

## Predict

> A program has a } too many in the middle. What would be lost if parse stopped there?

## Check

```bash
forja test compiler-and-vgpu --stage 30
```

Next: `forja stage compiler-and-vgpu 31`
