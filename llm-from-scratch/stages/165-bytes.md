# Stage 165: Bytes

**Edit:** `quantize.py` → `footprint`

## Context

Each stored scale costs bytes too, so smaller groups are not free.

## Your task

Return the bytes to store params: each matrix weight takes `bits` / 8 bytes, plus 2 bytes for each scale (one per column, or rows // group per column if group is given). Vectors take 4 bytes per number.

## Example

```python
>>> footprint({"embed": Tensor(np.zeros((8, 2)))}, 8)
20.0
```

## Predict

> In 32 bits your model takes 123,520 bytes. How many in int4 with groups of 8?

## Check

```bash
forja test llm-from-scratch --stage 165
```

Next: `forja stage llm-from-scratch 166`
