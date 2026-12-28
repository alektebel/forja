# Stage 6: Through many wires

**Edit:** `packets.py` → `write_packet`

## Context

A frame reaches only the computers on its own wire. To go further, you put a packet into the frame. It carries the addresses of the two ends, and they stay the same on the whole way.

## Your task

Return the packet as bytes: the 20 bytes of HEAD, and the data. The length counts both. First make the head with 0 as checksum. Then calculate the checksum of these 20 bytes and put it into bytes 10 and 11.

## Not in this stage

- 0x4000 means: do not cut this packet into pieces. So it has to fit into a frame, which holds 1500 bytes.

## Example

```python
>>> write_packet(Packet("10.0.1.2", "10.0.2.2", 17, b"hi")).hex(" ", 2)
'4500 0016 0000 4000 4011 23d4 0a00 0102 0a00 0202 6869'
```

## Predict

> The checksum does not cover the data. Who looks after that?

## Check

```bash
forja test tcp-ip-from-scratch --stage 6
```

Next: `forja stage tcp-ip-from-scratch 7`
