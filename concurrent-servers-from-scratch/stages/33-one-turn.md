# Stage 33: One turn

**Edit:** `loop.py` → `Loop.turn`

## Context

self.poll(readers, writers, seconds) sleeps until one of these sockets is ready, or the time is over. It returns two lists: who can be read, and who can be written. The real one is called select.

## Your task

Poll with the sockets in self.readers and self.writers, as lists, and with self.patience(). Call the function of each socket that is ready, first the readers. Skip a socket that is not in the table any more. Then ring, then run_soon.

## Example

```python
>>> loop = Loop(lambda r, w, s: (r, w), lambda: 0)
>>> loop.readers["ann"] = lambda: print("read ann")
>>> loop.writers["bob"] = lambda: print("write bob")
>>> loop.turn()
read ann
write bob
```

## Predict

> How can a socket be ready and not in the table any more?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 33
```

Next: `forja stage concurrent-servers-from-scratch 34`
