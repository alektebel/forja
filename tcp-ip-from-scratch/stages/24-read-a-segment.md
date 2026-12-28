# Stage 24: Read a segment

**Edit:** `segments.py` → `read_segment`

## Context

Other computers may add options to the head, so it can be longer than 20 bytes. We skip them. The high half of byte 12 says where the data begins, in steps of 4 bytes.

## Your task

Return the Segment in packet.data. Return None if there are fewer than 20 bytes, if port_checksum is not 0, or if the head is shorter than 20 bytes or longer than what is there.

## Not in this stage

- The most important option says how large segments may be. Without it, 536 bytes are certain to be fine. We send 1000 and are lucky, as almost all networks can carry them.

## Example

```python
>>> raw = write_segment("10.0.1.2", "10.0.2.2", Segment(50000, 80, 1000, 7, ACK, 8000, b"hi"))
>>> read_segment(Packet("10.0.1.2", "10.0.2.2", 6, raw))
<50000->80 ACK seq=1000 ack=7 window=8000 b'hi'>
```

## Predict

> Options are skipped here. What would go wrong if you thought that they were data?

## Check

```bash
forja test tcp-ip-from-scratch --stage 24
```

Next: `forja stage tcp-ip-from-scratch 25`
