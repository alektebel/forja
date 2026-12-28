# Stage 44: Who has to go?

**Edit:** `registers.py` → `victim`

## Context

Seven names are alive and only six registers are free for them. One has to wait outside, in a slot of the thread. Which one?

## Your task

Return the name in `names` whose last use comes latest. When it began does not matter.

## Example

```python
>>> victim(["x", "%4"], {"x": (0, 90), "%4": (7, 9)})
'x'
```

## Predict

> x is used in every line, and also last. What does it cost to put x into a slot?

## Check

```bash
forja test compiler-and-vgpu --stage 44
```

Next: `forja stage compiler-and-vgpu 45`
