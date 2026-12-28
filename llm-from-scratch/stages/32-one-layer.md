# Stage 32: One layer

**Edit:** `model.py` → `block`

## Context

A transformer layer does not replace its input: it adds to it. That way the original words are never lost, however many layers there are.

## Your task

Add to x the attention of its norm1-normalised copy. Then add to that the feedforward of its norm2-normalised copy.

## Example

```python
>>> block(x, w, lambda y: y * 0).shape == x.shape
True
```

## Predict

> If attention and feedforward both return zeros, what does the block return?

## Check

```bash
forja test llm-from-scratch --stage 32
```

Next: `forja stage llm-from-scratch 33`
