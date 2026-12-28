# Stage 22: Take turns

**Edit:** `balance.py` → `take_turns`

## Context

One server is not enough any more. You have three. The simplest fair way is to go round: a, b, c, a, b, c. But one of them may be down.

## Your task

Return the next server after `last` in the list, starting again at the front after the end. Skip servers that are not in `up`. If last is None, start at the first. If none is up, return None.

## Example

```python
>>> take_turns(['a', 'b', 'c'], {'a', 'c'}, last='a')
'c'
```

## Predict

> Only 'a' is up, and it was the last one. Who is next?

## Check

```bash
forja test infrastructure-from-scratch --stage 22
```

Next: `forja stage infrastructure-from-scratch 23`
