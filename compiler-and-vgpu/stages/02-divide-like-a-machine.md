# Stage 2: Divide like a machine

**Edit:** `bits.py` → `divide`

## Context

In Python, -7 // 2 is -4, because it always rounds down. Almost every processor cuts off the part after the point and gives -3.

## Your task

Return a / b without the part after the point, for positive and negative whole numbers. b is never 0.

## Example

```python
>>> divide(7, 2)
3
>>> divide(-7, 2)
-3
```

## Predict

> What is -1 / 5 on a machine, and what is -1 // 5 in Python?

## Check

```bash
forja test compiler-and-vgpu --stage 2
```

Next: `forja stage compiler-and-vgpu 3`
