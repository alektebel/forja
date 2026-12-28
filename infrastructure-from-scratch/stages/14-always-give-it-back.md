# Stage 14: Always give it back

**Edit:** `pool.py` → `Pool.use`

## Context

A read fails, the function ends early, and the connection is never returned. With a pool of eight, eight such errors are enough to empty it.

## Your task

Acquire a connection, await work(connection) and return its result. Release the connection in every case, also when work fails. The error still goes to the caller.

## Example

```python
>>> link = await pool.use(lambda connection: connection.read('a'))
```

## Predict

> The size is 2 and two reads fail. What happens to the third if nothing was released?

## Check

```bash
forja test infrastructure-from-scratch --stage 14
```

Next: `forja stage infrastructure-from-scratch 15`
