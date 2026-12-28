# Stage 23: A piece of a stream

**Edit:** `segments.py` → `write_segment`

## Context

Datagrams get lost, and long texts do not fit into one. TCP cuts the text into segments and gives each byte a number. So the other end can put them in order, and say what it has.

## Your task

Return the segment as bytes: the 20 bytes of HEAD, and the data. As in write_datagram, use port_checksum of everything, with protocol TCP and 0 in its place. It goes into bytes 16 and 17.

## Example

```python
>>> write_segment("10.0.1.2", "10.0.2.2", Segment(50000, 80, 1000, 0, SYN, 8000)).hex(" ", 2)
'c350 0050 0000 03e8 0000 0000 5002 1f40 b216 0000'
```

## Predict

> `seq` has 32 bits. After how many bytes do the numbers begin again?

## Check

```bash
forja test tcp-ip-from-scratch --stage 23
```

Next: `forja stage tcp-ip-from-scratch 24`
