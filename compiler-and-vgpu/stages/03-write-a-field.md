# Stage 3: Write a field

**Edit:** `bits.py` → `put`

## Context

An instruction must fit into one number of 32 bits. So the number is cut into fields: some bits for the operation, some for each register. Bit 0 is the rightmost.

## Your task

Return `word` with `value` written into the field that has `bits` bits and begins at bit `low`. The field is still empty. A value that is too large loses its upper bits. Store a negative one as value + 2**bits.

## Example

```python
>>> bin(put(0, 5, low=4, bits=4))
'0b1010000'
>>> bin(put(0, -1, low=0, bits=4))
'0b1111'
```

## Predict

> A field has 4 bits. What would happen to its neighbour if you wrote 20 into it?

## Check

```bash
forja test compiler-and-vgpu --stage 3
```

Next: `forja stage compiler-and-vgpu 4`
