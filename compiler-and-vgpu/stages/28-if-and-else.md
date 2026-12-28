# Stage 28: If and else

**Edit:** `parse.py` → `Parser.if_`

## Context

A program that cannot decide is only a calculator. The else is not needed, and it can be another if.

## Your task

Read if (condition) { }, and else if it is there. Return ("if", condition, then, other) with two lists. Without else, other is []. For else if, other is a list with that one if.

## Example

```python
>>> Parser("if (x) { }").if_()
('if', ('var', 'x'), [], [])
```

## Predict

> if, else if, else if, else: how many ifs are inside each other in the tree?

## Check

```bash
forja test compiler-and-vgpu --stage 28
```

Next: `forja stage compiler-and-vgpu 29`
