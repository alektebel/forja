# Stage 8: The same network?

**Edit:** `packets.py` → `inside`

## Context

Addresses are given out in blocks. 10.0.1.0/24 means: all addresses that have the same first 24 bits. So one line in a table is enough for a whole office.

## Your task

Return whether `ip` belongs to `net`. The number after the / says how many bits must be the same, from the left.

## Example

```python
>>> inside("10.0.1.77", "10.0.1.0/24"), inside("10.0.2.77", "10.0.1.0/24")
(True, False)
>>> inside("8.8.8.8", "0.0.0.0/0")
True
```

## Predict

> How many addresses are in 10.0.1.0/30?

## Check

```bash
forja test tcp-ip-from-scratch --stage 8
```

Next: `forja stage tcp-ip-from-scratch 9`
