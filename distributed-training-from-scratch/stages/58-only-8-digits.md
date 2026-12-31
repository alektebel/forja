# Stage 58: Only 8 digits

**Edit:** `short.py` → `bf16`

## Context

Short numbers need half of the memory and half of the wire. The type bfloat16 keeps the size of a number, but only 8 binary digits of it.

## Your task

Round each number to 8 binary digits, counted from its first one. np.frexp(x) splits x into a part from 0.5 to 1 and a power of 2. Round the part to steps of 1/256, and put both together with np.ldexp.

## Example

```python
>>> bf16(np.array([1.0, 1.001, 0.1, 255.5]))
array([1.00000000e+00, 1.00000000e+00, 1.00097656e-01, 2.56000000e+02])
```

## Predict

> What is the next number after 1 that bf16 knows?

## Check

```bash
forja test distributed-training-from-scratch --stage 58
```

Next: `forja stage distributed-training-from-scratch 59`
