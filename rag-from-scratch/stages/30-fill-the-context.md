# Stage 30: Fill the context

**Edit:** `generate.py` → `select_context`

## Context

Every chunk in the prompt costs tokens, and a model reads a long prompt badly. The context gets a budget of characters, filled in rank order.

## Your task

Return [(id, texts[id])] for ranked_ids in order while the total length stays within budget. Stop at the first chunk that does not fit.

## Example

```python
>>> select_context(['a', 'b'], {'a': 'xxxx', 'b': 'yyyy'}, 6)
[('a', 'xxxx')]
```

## Predict

> Why stop at the first chunk that does not fit, instead of skipping it and trying the next?

## Check

```bash
forja test rag-from-scratch --stage 30
```

Next: `forja stage rag-from-scratch 31`
