# Stage 145: The cost of training

**Edit:** `scaling.py` → `flops`

## Context

Each weight does a multiply-add for each token going forward, and twice as much going back: about 6 N D in all.

## Your task

Return 6 * n * tokens.

## Example

```python
>>> flops(10, 100)
6000
```

## Predict

> Does it count attention's scores?

## Check

```bash
forja test llm-from-scratch --stage 145
```

Next: `forja stage llm-from-scratch 146`
