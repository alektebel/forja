# Stage 26: Whose code is it?

**Edit:** `balance.py` → `owner`

## Context

A code also has a place on the circle. Walk forward from there: the first server you meet is responsible for it.

## Your task

Return the server at the first position that is not before place(key). If there is none until the end of the list, it is the first of the list, because a circle has no end.

## Example

```python
>>> ring = [(100, 'a'), (4294967295, 'b')]
>>> owner(ring, 'x')
'b'
```

## Predict

> A 4th server joins 3 others. About what share of the codes changes server?

## Check

```bash
forja test infrastructure-from-scratch --stage 26
```

Next: `forja stage infrastructure-from-scratch 27`
