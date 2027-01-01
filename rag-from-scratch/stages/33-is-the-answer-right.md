# Stage 33: Is the answer right?

**Edit:** `diagnose.py` → `answer_matches`

## Context

To find where an answer got lost, first decide whether it is right: the expected words appear in it.

## Your task

Return True if expected appears in answer, comparing in lowercase with every run of whitespace made one space.

## Example

```python
>>> answer_matches('Open  at 9 AM.', 'at 9 am')
True
```

## Predict

> The answer is '30 days', the expected words 'within 30 days'. A match?

## Check

```bash
forja test rag-from-scratch --stage 33
```

Next: `forja stage rag-from-scratch 34`
