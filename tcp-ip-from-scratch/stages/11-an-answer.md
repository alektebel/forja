# Stage 11: An answer?

**Edit:** `messages.py` → `read_ping`

## Context

The answer has the same shape. Only its kind is 0 in place of 8.

## Your task

Return the Ping in these bytes. Return None if there are fewer than 8, or if the checksum of everything is not 0.

## Example

```python
>>> read_ping(bytes.fromhex("08008f8e000700016869"))
Ping(kind=8, id=7, number=1, data=b'hi')
>>> read_ping(bytes.fromhex("08008f8e000700016868")) is None
True
```

## Predict

> Which mistakes would this checksum not find?

## Check

```bash
forja test tcp-ip-from-scratch --stage 11
```

Next: `forja stage tcp-ip-from-scratch 12`
