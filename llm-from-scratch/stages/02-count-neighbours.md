# Stage 2: Count neighbours

**Edit:** `tokenizer.py` → `count_pairs`

## Context

A model reads text in pieces called tokens. Single bytes are very small pieces. To find better ones, see which bytes keep appearing side by side.

## Your task

Return a dict from each (left, right) pair of neighbours to how often it appears.

## Example

```python
>>> count_pairs([1, 2, 1, 2])
{(1, 2): 2, (2, 1): 1}
```

## Predict

> How many pairs are there in [5, 5, 5]?

## Check

```bash
forja test llm-from-scratch --stage 2
```

Next: `forja stage llm-from-scratch 3`
