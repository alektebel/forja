# Stage 6: Make room

**Edit:** `cache.py` → `LRU.put`

## Context

Memory is full and a new entry arrives. Something has to go, and your dict already knows what: the first key is the oldest.

## Your task

Store the entry as the most recently used. If there are now more than self.size entries, remove the least recently used one.

## Example

```python
>>> lru = LRU(2)
>>> for key in 'abc': lru.put(key, 0)
>>> list(lru.entries)
['b', 'c']
```

## Predict

> The size is 2, and a and b are inside. You put a again. What leaves?

## Check

```bash
forja test infrastructure-from-scratch --stage 6
```

Next: `forja stage infrastructure-from-scratch 7`
