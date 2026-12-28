# Stage 45: Two counts of the same clicks

**Edit:** `copies.py` → `merge_counts`

## Context

Two data centres count clicks and tell each other their numbers. Messages can arrive twice or in the wrong order, so adding them would count clicks twice.

## Your task

a and b map each machine to the clicks it has counted. For each machine in either of them, keep the larger number. Return a new dict.

## Example

```python
>>> merge_counts({'x': 3, 'y': 1}, {'x': 2, 'z': 4}) == {'x': 3, 'y': 1, 'z': 4}
True
```

## Predict

> The same message arrives three times. What changes after the first?

## Check

```bash
forja test infrastructure-from-scratch --stage 45
```

Next: `forja stage infrastructure-from-scratch 46`
