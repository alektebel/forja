# Stage 16: One answer

**Edit:** `visit.py` → `Visit.reply`

## Context

A Visit is one conversation. It knows no network: answers are only collected in `out`, and others send them. So each server in this course can use it.

## Your task

Add the answer to these words to self.out, as bytes from write_reply. self.store.run(words) finds the answer. Only QUIT, in large or small letters, is for us: answer "OK" and set self.over to True.

## Example

```python
>>> visit = Visit(Store(lambda: 0))
>>> visit.reply([b"PING"]); visit.reply([b"quit"])
>>> visit.out, visit.over
(b'+PONG\r\n+OK\r\n', True)
```

## Predict

> Why does the store not know QUIT?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 16
```

Next: `forja stage concurrent-servers-from-scratch 17`
