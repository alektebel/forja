# Stage 138: One slope per head

**Edit:** `positions.py` → `slopes`

## Context

ALiBi (Press et al. 2022) adds no table: it lowers each score by slope times the distance. Each head gets its own slope, some short-sighted, some long.

## Your task

Return the array 2^(-8 (h + 1) / heads) for h in 0 .. heads - 1.

## Example

```python
>>> slopes(2).tolist()
[0.0625, 0.00390625]
```

## Predict

> Which head looks furthest back?

## Check

```bash
forja test llm-from-scratch --stage 138
```

Next: `forja stage llm-from-scratch 139`
