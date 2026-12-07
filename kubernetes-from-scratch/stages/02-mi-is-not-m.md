# Stage 2: Mi is not M

**Edit:** `quantity.py` → `parse_memory`

## Context

Memory suffixes come in two families. Mi is 2**20 bytes, M is 10**6, and a lowercase m means milli. Writing 128m gives a container one byte.

## Your task

In quantity.py, write parse_memory(text): bytes as an int, rounded up. Handle Ki, Mi, Gi, Ti (powers of 1024), k, M, G, T (powers of 1000), a bare number (bytes) and m (thousandths of a byte).

## Example edit

```python
return _ceil(_number(text[:-len(suffix)]) * _MEMORY[suffix])
```

## Predict

> How many bytes is "128m"?

## Check

```bash
forja test kubernetes-from-scratch --stage 2
```

Next: `forja stage kubernetes-from-scratch 3`
