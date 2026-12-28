# TCP/IP From Scratch

The network stack of a computer, from the bytes on the cable to a page for the real curl: frames, packets, routers, and a TCP that survives losses and finds out how fast a line is.

**54 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke tcp-ip-from-scratch
```

## Your first stage

A cable carries bytes and knows nothing else. So two computers must agree what each byte means. On Ethernet, the first 14 say who it is for, who sent it, and what is inside.

Return the frame as bytes: `to`, `sender`, `kind` (2 bytes, the large end first), then the data. If the whole has less than 60 bytes, add zeros at the end.

```python
>>> frame = Frame("02:00:00:00:00:02", "02:00:00:00:00:01", 0x0800, b"hi")
>>> write_frame(frame)[:18].hex(" ")
'02 00 00 00 00 02 02 00 00 00 00 01 08 00 68 69 00 00'
>>> len(write_frame(frame))
60
```

Predict: The receiver gets 46 bytes of data. How could it find out that only 2 of them are real?

```bash
forja guide tcp-ip-from-scratch 1
forja test tcp-ip-from-scratch --stage 1
```
