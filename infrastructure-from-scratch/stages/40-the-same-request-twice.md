# Stage 40: The same request twice

**Edit:** `clicks.py` → `Once.run`

## Context

A client asks for a new link. The answer gets lost, so it asks again, and now there are two links. For a payment that would be worse. So the client sends a key with each request.

## Your task

If the key came before with a different request, raise ValueError. If its work is done, return the kept result. Otherwise do the work with self.flights.run(key, work), keep the result in self.done and return it. A failure is not kept.

## Not in this stage

- Keys are kept for ever here. A real service forgets them after a day or so.

## Example

```python
>>> await once.run('key1', 'create x', work)
'a1'
>>> await once.run('key1', 'create x', work)      # work does not run again
'a1'
```

## Predict

> The second request comes while the first is still running. How often does the work run?

## Check

```bash
forja test infrastructure-from-scratch --stage 40
```

Next: `forja stage infrastructure-from-scratch 41`
