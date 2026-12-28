# Stage 46: Give out the registers

**Edit:** `registers.py` → `allocate`

## Context

All is prepared. Go through the names as they begin, give each a register, and take it back when the name is finished. If there is none left, somebody has to go.

## Your task

Take the names by their first use. Those whose last use is at or before that moment are finished. Give the first free register. If there is none, the victim, perhaps the new name, goes to the next slot: 0, 1, 2, ... If it is an older name, the new one takes over its register.

## Example

```python
>>> allocate({"x": (0, 9), "%1": (1, 2), "%2": (2, 3)})
{'x': 'r0', '%1': 'r1', '%2': 'r1'}
```

## Predict

> %1 is read for the last time at 2, and %2 is written there. Why can they share?

## Check

```bash
forja test compiler-and-vgpu --stage 46
```

Next: `forja stage compiler-and-vgpu 47`
