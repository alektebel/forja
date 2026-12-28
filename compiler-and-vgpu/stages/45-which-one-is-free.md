# Stage 45: Which one is free?

**Edit:** `registers.py` → `free_register`

## Context

Now give out the registers. A register is free if nobody who is alive has it. Names that are finished do not count, even if they had one before.

## Your task

`alive` is a list of names, and `places` says where each name lives. Return the first register in FREE that no name in `alive` has. If there is none, return None.

## Example

```python
>>> free_register(["y"], {"x": "r0", "y": "r1"})
'r0'
>>> free_register(["x", "y"], {"x": "r0", "y": "r1"})
'r2'
```

## Predict

> `places` has ten names. How can there be a free register?

## Check

```bash
forja test compiler-and-vgpu --stage 45
```

Next: `forja stage compiler-and-vgpu 46`
