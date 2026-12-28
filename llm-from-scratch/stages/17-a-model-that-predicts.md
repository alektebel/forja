# Stage 17: A model that predicts

**Edit:** `bigram.py` → `bigram_logits`

## Context

Counts become scores through the logarithm. A pair never seen has count 0, and log(0) does not exist.

## Your task

Return log(count + 1) for every possible next token, using the table row of the last id.

## Example

```python
>>> bigram_logits([[0, 7], [1, 0]], [0])
[0.0, 2.079...]
```

## Predict

> Two texts end with the same word but start differently. Can this model give them different scores?

## Check

```bash
forja test llm-from-scratch --stage 17
```

Next: `forja stage llm-from-scratch 18`
