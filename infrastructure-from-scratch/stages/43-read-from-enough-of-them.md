# Stage 43: Read from enough of them

**Edit:** `copies.py` → `read_copies`

## Context

You wrote to 2 of 3 machines. If you read from 1, it may be the third one. If you read from 2, at least one of them has the new item.

## Your task

Ask all replicas at the same time with replica.read(key). Take the first `need` answers and return the newest.

## Example

```python
>>> await read_copies(sim, replicas, 'a', need=2)
((1, 'me'), 'x')
```

## Predict

> You have 5 machines and write to 3. From how many must you read to be sure?

## Check

```bash
forja test infrastructure-from-scratch --stage 43
```

Next: `forja stage infrastructure-from-scratch 44`
