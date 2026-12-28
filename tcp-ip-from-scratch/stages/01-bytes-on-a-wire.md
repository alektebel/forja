# Stage 1: Bytes on a wire

**Edit:** `frames.py` → `write_frame`

## Context

A cable carries bytes and knows nothing else. So two computers must agree what each byte means. On Ethernet, the first 14 say who it is for, who sent it, and what is inside.

## Your task

Return the frame as bytes: `to`, `sender`, `kind` (2 bytes, the large end first), then the data. If the whole has less than 60 bytes, add zeros at the end.

## Not in this stage

- Real frames also have 4 bytes at the end that show if something broke. The network card makes and checks them.

## Example

```python
>>> frame = Frame("02:00:00:00:00:02", "02:00:00:00:00:01", 0x0800, b"hi")
>>> write_frame(frame)[:18].hex(" ")
'02 00 00 00 00 02 02 00 00 00 00 01 08 00 68 69 00 00'
>>> len(write_frame(frame))
60
```

## Predict

> The receiver gets 46 bytes of data. How could it find out that only 2 of them are real?

## Check

```bash
forja test tcp-ip-from-scratch --stage 1
```

Next: `forja stage tcp-ip-from-scratch 2`
