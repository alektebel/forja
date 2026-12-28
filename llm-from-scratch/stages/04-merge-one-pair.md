# Stage 4: Merge one pair

**Edit:** `tokenizer.py` → `merge`

## Context

Once a pair is chosen it becomes a single new token everywhere in the text.

## Your task

Return a new list where every occurrence of the pair, found left to right, is replaced by new_id.

## Example

```python
>>> merge([1, 2, 3, 1, 2], (1, 2), 256)
[256, 3, 256]
```

## Predict

> What does [5, 5, 5] become when (5, 5) turns into 256?

## Check

```bash
forja test llm-from-scratch --stage 4
```

Next: `forja stage llm-from-scratch 5`
