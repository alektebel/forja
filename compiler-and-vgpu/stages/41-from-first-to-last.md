# Stage 41: From first to last

**Edit:** `registers.py` → `live_ranges`

## Context

Two names can share a register if one is finished before the other begins. So you need the time in which each is alive.

## Your task

Return a dict from each name to (first, last): the places in `code` where it is used for the first and the last time.

## Example

```python
>>> live_ranges([("LI", "x", 0), ("TID", "%1"), ("ST", "%1", "x")])
{'x': (0, 2), '%1': (1, 2)}
```

## Predict

> A name is used at 3, 7 and 20. Can another use its register at 10?

## Check

```bash
forja test compiler-and-vgpu --stage 41
```

Next: `forja stage compiler-and-vgpu 42`
