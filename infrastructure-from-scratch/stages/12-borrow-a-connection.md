# Stage 12: Borrow a connection

**Edit:** `pool.py` → `Pool.acquire`

## Context

Before you can ask a database you open a connection. That takes 0.1 seconds, twice as long as the question, and the database allows only ten.

## Your task

Return a connection. First choice: one from self.idle. Second: open one with await self.connect(), if self.opened is still below self.size; count it before you wait. Otherwise add a new self.sim.event() to self.waiting and return what it gives you.

## Not in this stage

- If connect() fails, its place stays counted and is lost. A real pool gives it back.

## Example

```python
>>> connection = await pool.acquire()
```

## Predict

> The size is 2 and both are lent out. How many connections does the third caller open?

## Check

```bash
forja test infrastructure-from-scratch --stage 12
```

Next: `forja stage infrastructure-from-scratch 13`
