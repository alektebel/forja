# Stage 20: No peeking

**Edit:** `attention.py` → `mask_future`

## Context

In training the model sees the whole sentence, including the words it should guess. It must not look ahead.

## Your task

Row i holds the scores of token i. Return new rows where the scores of all later tokens are -inf.

## Example

```python
>>> mask_future([[1.0, 2.0], [3.0, 4.0]])
[[1.0, -inf], [3.0, 4.0]]
```

## Predict

> In a 3 x 3 table, how many scores become -inf?

## Check

```bash
forja test llm-from-scratch --stage 20
```

Next: `forja stage llm-from-scratch 21`
