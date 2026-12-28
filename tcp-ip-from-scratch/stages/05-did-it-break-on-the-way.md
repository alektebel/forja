# Stage 5: Did it break on the way?

**Edit:** `packets.py` → `checksum`

## Context

Bytes can change on the way. So the sender adds them up and sends the sum too. The receiver adds up everything, the sum included, and gets 0 if all is well.

## Your task

Add up the bytes in pairs, each pair as one number, the large end first. If one byte is left, a 0 follows it. While the sum is above 0xFFFF, add what is above the lowest 16 bits to them. Return 0xFFFF - sum.

## Example

```python
>>> hex(checksum(bytes([0, 1, 0, 2])))
'0xfffc'
>>> checksum(bytes([0, 1, 0, 2, 0xFF, 0xFC]))
0
```

## Predict

> Two pairs change places. Does the checksum notice?

## Check

```bash
forja test tcp-ip-from-scratch --stage 5
```

Next: `forja stage tcp-ip-from-scratch 6`
