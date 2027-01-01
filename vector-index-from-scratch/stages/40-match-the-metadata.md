# Stage 40: Match the metadata

**Edit:** `filters.py` → `matches`

## Context

Users search inside a subset: only patents, only 2021. Each key has metadata like {'source': 'news', 'year': 2021}; a filter where allows values per field.

## Your task

Return True if every field of where allows info's value: equal to it, or, when the allowed value is a set, list or tuple, one of its items. A missing field does not match.

## Example

```python
>>> matches({'year': 2020}, {'year': {2019, 2020}})
True
```

## Predict

> matches({'year': 2020}, {}) is True or False?

## Check

```bash
forja test vector-index-from-scratch --stage 40
```

Next: `forja stage vector-index-from-scratch 41`
