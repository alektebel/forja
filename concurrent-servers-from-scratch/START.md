# Concurrent Servers From Scratch

A server that speaks the language of Redis, built four times: for one client after the other, with threads, on an event loop, and with async and await made by hand. The real redis-cli talks to it.

**56 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke concurrent-servers-from-scratch
```

## Your first stage

You will build a server that understands the language of Redis, a famous store of keys and values. A client sends lines, but the network cuts them anywhere. So the first question is always: is all of it here?

A line ends with b"\r\n". Return the first line without its end, and everything after it. If the end has not come yet, return None. If the line, complete or not, has more than LINE bytes, raise ValueError.

```python
>>> take_line(b"PING\r\nmore")
(b'PING', b'more')
>>> take_line(b"PING\r") is None
True
```

Predict: What could somebody do to your server if there were no LINE?

```bash
forja guide concurrent-servers-from-scratch 1
forja test concurrent-servers-from-scratch --stage 1
```
