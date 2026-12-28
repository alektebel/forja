# Stage 42: When is it saved?

**Edit:** `copies.py` → `write_copies`

## Context

Three machines store each item. If you wait for all three, one dead machine stops every write. If you wait for one, that one may die with the only copy.

## Your task

Each machine is a replica. Write the item to all of them at the same time with replica.write(key, item). Finish as soon as `need` of them have it: sim.first waits for that (see the top of world.py). If that is not possible, the error is Unavailable.

## Not in this stage

- An error means 'not sure', not 'no': one machine may have the item, and may show it later.

## Example

```python
>>> await write_copies(sim, replicas, 'a', ((1, 'me'), 'x'), need=2)
```

## Predict

> Three machines answer after 1, 2 and 9 seconds, and you need 2. How long does the write take?

## Check

```bash
forja test infrastructure-from-scratch --stage 42
```

Next: `forja stage infrastructure-from-scratch 43`
