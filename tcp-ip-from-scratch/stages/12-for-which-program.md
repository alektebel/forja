# Stage 12: For which program?

**Edit:** `messages.py` → `port_checksum`

## Context

A packet reaches a computer, but many programs run there. So the data begins with a port, a number for each program. If the packet comes to the wrong computer, its ports mean nothing. Therefore the addresses are checked again.

## Your task

Return the checksum of these bytes, one after the other: `sender` and `to` (4 bytes each), `protocol` and the length of `data` (2 bytes each), and `data`.

## Example

```python
>>> port_checksum("10.0.1.2", "10.0.2.2", 17, b"hi")
32895
>>> port_checksum("10.0.1.2", "10.0.2.3", 17, b"hi")
32894
```

## Predict

> These 12 bytes are not sent. How does the receiver get them?

## Check

```bash
forja test tcp-ip-from-scratch --stage 12
```

Next: `forja stage tcp-ip-from-scratch 13`
