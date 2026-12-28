# Stage 7: Is this a packet?

**Edit:** `packets.py` → `read_packet`

## Context

This data may come from anywhere in the world. The length in it can be a lie, and so can everything else. Look at it before you believe it.

## Your task

Return the Packet. The low half of the first byte says how long the head is, in steps of 4 bytes. The data goes from there to the length. Return None if the high half is not 4, the head has less than 20 bytes, its checksum is not 0, or the head or the length is too long.

## Not in this stage

- A large packet can also be cut into pieces. We do not put them together again.

## Example

```python
>>> raw = bytes.fromhex("4500001600004000401123d40a0001020a0002026869")
>>> read_packet(raw + bytes(24))
Packet(sender='10.0.1.2', to='10.0.2.2', protocol=17, data=b'hi', ttl=64)
>>> read_packet(raw[:-1]) is None
True
```

## Predict

> A frame has at least 46 bytes of data. How do you know now which of them are real?

## Check

```bash
forja test tcp-ip-from-scratch --stage 7
```

Next: `forja stage tcp-ip-from-scratch 8`
