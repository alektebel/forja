# Stage 43: Alive in the next round

**Edit:** `registers.py` → `stretch`

## Context

A variable is set before a loop and read at its beginning. In the middle, its register seems free. If somebody takes it, the first round is right and the second is wrong.

## Your task

Return the ranges, but if a name begins before a loop and its last use is inside, let it live to the end of that loop. `loops` has inner loops before outer ones. Do not change `ranges`.

## Example

```python
>>> stretch({"x": (0, 5), "%1": (4, 6)}, [(3, 9)])
{'x': (0, 9), '%1': (4, 6)}
```

## Predict

> %1 begins and ends inside the loop. Why can it stay as it is?

## Check

```bash
forja test compiler-and-vgpu --stage 43
```

Next: `forja stage compiler-and-vgpu 44`
