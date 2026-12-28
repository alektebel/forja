# Stage 26: Always the same speed

**Edit:** `blocks.py` → `next_target`

## Context

New computers join, and blocks come faster. There is nobody who could make it harder. So a rule does it, from the times in the blocks.

## Your task

The last WINDOW blocks should have taken WINDOW * SPACING seconds. Return the target times the real seconds, divided by the planned ones, rounded down. Count at most 4 times the planned seconds, and at least a quarter. Never return more than EASIEST.

## Example

```python
>>> next_target(2**240, 1200) == 2**241       # planned were 600
True
>>> next_target(2**240, 300) == 2**239
True
```

## Predict

> Blocks come too fast. Must the target get larger or smaller?

## Check

```bash
forja test blockchain-from-scratch --stage 26
```

Next: `forja stage blockchain-from-scratch 27`
