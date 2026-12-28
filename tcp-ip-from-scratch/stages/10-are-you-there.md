# Stage 10: Are you there?

**Edit:** `messages.py` → `write_ping`

## Context

A ping is the simplest message for a packet: please send this back. It shows if the way works, in both directions.

## Your task

Return the ping as bytes: `kind` and 0 in one byte each, then the checksum, `id` and `number` in 2 bytes each, then the data. The checksum is that of the whole, made with 0 in its place.

## Example

```python
>>> write_ping(Ping(8, 7, 1, b"hi")).hex(" ")
'08 00 8f 8e 00 07 00 01 68 69'
```

## Predict

> You send three pings at once. How do you know which answer belongs to which?

## Check

```bash
forja test tcp-ip-from-scratch --stage 10
```

Next: `forja stage tcp-ip-from-scratch 11`
