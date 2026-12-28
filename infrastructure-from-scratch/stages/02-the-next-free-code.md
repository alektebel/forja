# Stage 2: The next free code

**Edit:** `links.py` → `Shortener.next_code`

## Context

Codes come from a counter. But people can also choose their own code, and one day the counter arrives at it.

## Your task

Add 1 to self.count and encode it. If that code is already in self.links, go on to the next number. Return the first free code.

## Example

```python
>>> s = Shortener(count=9)
>>> s.next_code()
'a'
```

## Predict

> The count is 9 and somebody already owns 'a'. What do you return?

## Check

```bash
forja test infrastructure-from-scratch --stage 2
```

Next: `forja stage infrastructure-from-scratch 3`
