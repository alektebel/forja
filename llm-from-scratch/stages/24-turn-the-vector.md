# Stage 24: Turn the vector

**Edit:** `rope.py` → `rotate`

## Context

Rotate two vectors by their positions and their dot product depends only on the distance between them. That is how attention learns 'three words back'.

## Your task

Turn each neighbouring pair (x, y) by its angle a from the last stage: the new pair is (x cos a - y sin a, x sin a + y cos a). Return a new list. This is called RoPE, rotary position embedding.

## Example

```python
>>> rotate([1.0, 0.0], 1)
[0.5403..., 0.8414...]
```

## Predict

> Does the length of the vector change?

## Check

```bash
forja test llm-from-scratch --stage 24
```

Next: `forja stage llm-from-scratch 25`
