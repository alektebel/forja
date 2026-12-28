# Stage 23: An angle for every position

**Edit:** `rope.py` → `angles`

## Context

Attention does not know the order of tokens. We will give each position its own rotation. Pairs of numbers turn at different speeds, like the hands of a clock.

## Your task

Return size // 2 angles. Pair i turns by pos * base ** (-2 * i / size).

## Example

```python
>>> angles(3, 4, base=100.0)
[3.0, 0.3]
```

## Predict

> Which pair turns fastest, the first or the last?

## Check

```bash
forja test llm-from-scratch --stage 23
```

Next: `forja stage llm-from-scratch 24`
