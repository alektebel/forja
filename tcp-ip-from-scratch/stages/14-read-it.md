# Stage 14: Read it

**Edit:** `messages.py` → `read_datagram`

## Context

You need the addresses for the checksum, so this function gets the whole packet.

## Your task

Return the Datagram in packet.data. Return None if there are fewer than 8 bytes, if the length is below 8 or more than there is, or if the checksum is wrong. If the checksum in it is 0, do not check. What comes after the length does not belong to it.

## Example

```python
>>> read_datagram(Packet("10.0.1.2", "10.0.2.2", 17, bytes.fromhex("13880035000a6cb06869")))
Datagram(from_port=5000, to_port=53, data=b'hi')
```

## Predict

> The length is already in the packet. What could happen if you trusted this second one without a look?

## Check

```bash
forja test tcp-ip-from-scratch --stage 14
```

Next: `forja stage tcp-ip-from-scratch 15`
