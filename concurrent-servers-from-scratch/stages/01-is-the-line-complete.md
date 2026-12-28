# Stage 1: Is the line complete?

**Edit:** `messages.py` → `take_line`

## Context

You will build a server that understands the language of Redis, a famous store of keys and values. A client sends lines, but the network cuts them anywhere. So the first question is always: is all of it here?

## Your task

A line ends with b"\r\n". Return the first line without its end, and everything after it. If the end has not come yet, return None. If the line, complete or not, has more than LINE bytes, raise ValueError.

## Example

```python
>>> take_line(b"PING\r\nmore")
(b'PING', b'more')
>>> take_line(b"PING\r") is None
True
```

## Predict

> What could somebody do to your server if there were no LINE?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 1
```

Next: `forja stage concurrent-servers-from-scratch 2`
