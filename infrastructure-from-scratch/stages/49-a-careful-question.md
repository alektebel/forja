# Stage 49: A careful question

**Edit:** `service.py` → `Service.ask_database`

## Context

All your protections meet here, around one read. The order matters: do the cheap checks first, and always tell the breaker how it went.

## Your task

Raise Unavailable if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3), or if the breaker does not allow it. Then read the code through the pool. Waiting for a connection and reading may take 0.5 seconds together. However the read ends, tell the breaker if it worked. Return the link, or let the error through.

## Example

```python
>>> link = await service.ask_database('code1')
```

## Predict

> Visitors may queue for 0.3 seconds, and the limit is 0.5. What would happen if they could queue for 0.5?

## Check

```bash
forja test infrastructure-from-scratch --stage 49
```

Next: `forja stage infrastructure-from-scratch 50`
