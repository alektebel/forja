# Stage 15: From words to an answer

**Edit:** `store.py` → `Store.run`

## Context

COMMANDS, below the class, says for each name how many words must follow, and what to do. A mistake of the client is no reason to stop the server: the client gets it as an answer.

## Your task

The first word is the name, in large or small letters. Do the work from COMMANDS with the other words, and return its result. Return, do not raise, a ValueError: "unknown command", "wrong number of arguments", or the one that the work raised.

## Example

```python
>>> store = Store(lambda: 0)
>>> store.run([b"set", b"a", b"1"]), store.run([b"GET", b"a"])
('OK', b'1')
>>> store.run([b"GET"])
ValueError('wrong number of arguments')
```

## Predict

> Why catch only ValueError, and not every Exception?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 15
```

Next: `forja stage concurrent-servers-from-scratch 16`
