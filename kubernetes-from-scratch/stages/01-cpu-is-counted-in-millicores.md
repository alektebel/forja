# Stage 1: CPU is counted in millicores

**Edit:** `quantity.py` → `parse_cpu`

## Context

Every scheduling decision starts from a string like "500m". CPU is counted in thousandths of a core, and the API server keeps it exact.

## Your task

In quantity.py, write parse_cpu(text): millicores as an int. "500m" is 500, "2" is 2000, "0.5" is 500. Round up to a whole millicore. Raise ValueError for anything else. _number() and _ceil() are provided.

## Example edit

```python
return _ceil(_number(text) * 1000)
```

## Predict

> Is "0.1" exactly 100 millicores if you multiply a float by 1000?

## Check

```bash
forja test kubernetes-from-scratch --stage 1
```

Next: `forja stage kubernetes-from-scratch 2`
