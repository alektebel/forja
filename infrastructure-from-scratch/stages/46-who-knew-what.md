# Stage 46: Who knew what?

**Edit:** `copies.py` → `compare`

## Context

Two machines changed the same link while they could not talk. Is one change newer, or did neither know about the other? A clock cannot say, but counting changes can.

## Your task

a and b map each machine to how many of its changes are included. Return "same"; "before" if b includes all of a and more; "after" if a includes all of b and more; "conflict" if each has something the other lacks.

## Example

```python
>>> compare({'x': 1}, {'x': 1, 'y': 1})
'before'
>>> compare({'x': 2}, {'x': 1, 'y': 1})
'conflict'
```

## Predict

> a is {x: 1} and b is {y: 1}. Which one came first?

## Check

```bash
forja test infrastructure-from-scratch --stage 46
```

Next: `forja stage infrastructure-from-scratch 47`
