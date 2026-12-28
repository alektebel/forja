# Stage 41: Which copy is right?

**Edit:** `copies.py` → `newest`

## Context

The data now lives on three machines. One was away for a while, and gives an old answer. Every item carries a version, so you can tell.

## Your task

Return the item (version, value) with the highest version. Ignore None, which means that a machine does not have it. If nothing is left, return None.

## Example

```python
>>> newest([((1, 'a'), 'old'), None, ((2, 'b'), 'new')])
((2, 'b'), 'new')
```

## Predict

> Two machines write at the same moment, with versions (5, 'a') and (5, 'b'). Which one wins, and does every reader agree?

## Check

```bash
forja test infrastructure-from-scratch --stage 41
```

Next: `forja stage infrastructure-from-scratch 42`
