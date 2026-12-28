# Stage 52: Play it

**Edit:** `attack.py` → `race`

## Context

A formula can be wrong, and you would not notice. So play the attack many times and count. `python3 run.py` puts both numbers side by side.

## Your task

Each new block is his if random.random() < share, else it belongs to the others. First play until the others have `confirmations` blocks, whatever happens. Go on until he has more than they have, and return True. If he is 50 behind, he gives up: return False.

## Example

```python
>>> from random import Random
>>> dice = Random(1)
>>> sum(race(0.3, 3, dice) for _ in range(1000)) / 1000       # risk(0.3, 3) is 0.18
0.178
```

## Predict

> Why can you not simply play until he wins?

## Check

```bash
forja test blockchain-from-scratch --stage 52
```

You finished the course.
