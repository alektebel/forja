# Stage 137: Waves for positions

**Edit:** `positions.py` → `sinusoid`

## Context

Attention does not see order: shuffle the keys and the mix is the same. The first transformer added a fixed table of waves to the tokens, each column a different speed.

## Your task

Return a (T, C) array: column 2i is sin(t / 10000^(2i / C)), column 2i + 1 is cos of the same angle.

## Example

```python
>>> sinusoid(2, 4).round(3).tolist()
[[0.0, 1.0, 0.0, 1.0], [0.841, 0.54, 0.01, 1.0]]
```

## Predict

> Position 96 was never seen in training. Does this table have a row for it?

## Check

```bash
forja test llm-from-scratch --stage 137
```

Next: `forja stage llm-from-scratch 138`
