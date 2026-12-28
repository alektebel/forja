# Stage 18: send takes what it can

**Edit:** `blocking.py` → `send_all`

## Context

Now the network. sock.send(data) puts bytes into a buffer of the system. It may take only a part of them, and tells you how much. If you do not look, the rest is lost.

## Your task

Send all of data with sock.send, which returns how many bytes it took. Go on until nothing is left. Do not use sendall: that is what you write here.

## Example

```python
>>> class Small:
...     def send(self, data):
...         print(data[:3]); return min(3, len(data))
>>> send_all(Small(), b"12345678")
b'123'
b'456'
b'78'
```

## Predict

> If there is no room at all, this send waits. Who else waits then?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 18
```

Next: `forja stage concurrent-servers-from-scratch 19`
