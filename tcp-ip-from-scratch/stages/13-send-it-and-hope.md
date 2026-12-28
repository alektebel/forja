# Stage 13: Send it and hope

**Edit:** `messages.py` → `write_datagram`

## Context

The simplest thing for a program to send is a datagram: ports, length, checksum, data. If it gets lost, nobody tells you. For a short question that is fine, because you can ask again.

## Your task

Return it as bytes: `from_port`, `to_port`, the length with these 8 bytes, the checksum (2 bytes each), then the data. Use port_checksum with 0 in its place and protocol UDP. If the checksum is 0, write 0xFFFF.

## Example

```python
>>> write_datagram("10.0.1.2", "10.0.2.2", Datagram(5000, 53, b"hi")).hex(" ", 2)
'1388 0035 000a 6cb0 6869'
```

## Predict

> Add 0xFFFF to a sum and fold it. What is the difference to adding 0?

## Check

```bash
forja test tcp-ip-from-scratch --stage 13
```

Next: `forja stage tcp-ip-from-scratch 14`
