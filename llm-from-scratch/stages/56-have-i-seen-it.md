# Stage 56: Have I seen it?

**Edit:** `copies.py` → `Bloom.__contains__`

## Context

A thing was seen if all of its places are set. Other things may have set them all by chance: then the filter is wrong. It is never wrong the other way.

## Your task

Return True if all places of `thing` are 1, else False. Then `thing in bloom` works.

## Example

```python
>>> bloom = Bloom(10); bloom.add("x"); "x" in bloom, "y" in bloom
(True, False)
```

## Predict

> The filter says 'seen' for a new line. What happens to that line, and how bad is that?

## Check

```bash
forja test llm-from-scratch --stage 56
```

Next: `forja stage llm-from-scratch 57`
