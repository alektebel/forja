# Stage 25: Put servers on a ring

**Edit:** `balance.py` → `build_ring`

## Context

Each server has its own cache. If a code goes to any server, all of them load the same link. Better: one code, one server. Imagine the numbers up to 2**32 as a circle.

## Your task

Return a sorted list of (position, server). Every server has `copies` positions: place("a-0"), place("a-1") and so on for server "a".

## Example

```python
>>> build_ring(['a', 'b'], copies=1)
[(888299375, 'b'), (2707812305, 'a')]
```

## Predict

> With one position each, would 5 servers get equal parts of the circle?

## Check

```bash
forja test infrastructure-from-scratch --stage 25
```

Next: `forja stage infrastructure-from-scratch 26`
