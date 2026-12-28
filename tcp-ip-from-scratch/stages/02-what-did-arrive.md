# Stage 2: What did arrive?

**Edit:** `frames.py` → `read_frame`

## Context

Now the other side. Everything that arrives was made by somebody else, perhaps with mistakes. So reading always has two results: the thing, or None.

## Your task

Return the Frame in these bytes. The addresses are text again, and `kind` is a number. The data is everything after the first 14 bytes, zeros included. With less than 14 bytes, return None.

## Example

```python
>>> read_frame(bytes.fromhex("020000000002 020000000001 0800") + b"hi")
Frame(to='02:00:00:00:00:02', sender='02:00:00:00:00:01', kind=2048, data=b'hi')
>>> read_frame(b"hello") is None
True
```

## Predict

> Should you remove the zeros at the end of the data?

## Check

```bash
forja test tcp-ip-from-scratch --stage 2
```

Next: `forja stage tcp-ip-from-scratch 3`
