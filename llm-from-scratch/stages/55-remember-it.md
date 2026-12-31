# Stage 55: Remember it

**Edit:** `copies.py` → `Bloom.add`

## Context

Each thing has its own `marks` places in the row, which self.places gives you. To remember it, set all of them.

## Your task

Set all places of `thing` in self.memory to 1.

## Example

```python
>>> bloom = Bloom(10); bloom.add(("a", "b"))
>>> sum(bloom.memory) == len(set(bloom.places(("a", "b"))))
True
```

## Predict

> Two things share a place. What happens to it when you add the second?

## Check

```bash
forja test llm-from-scratch --stage 55
```

Next: `forja stage llm-from-scratch 56`
