# Stage 7: Who comes first?

**Edit:** `value.py` → `order`

## Context

You will walk back from the result to the beginning. A number that was used twice must wait until both parts have arrived. So you need the right order.

## Your task

Return a list of all Values that `end` was made of, with `end` itself as the last. Each one comes once, and after all its inputs. A chain can have 30000 steps, too deep for a function that calls itself.

## Example

```python
>>> a = Value(2); b = a * a; c = b + a
>>> order(c)
[Value(2), Value(4), Value(6)]
```

## Predict

> In c = b + a, what would go wrong if the walk came to `a` before `b`?

## Check

```bash
forja test autograd-from-scratch --stage 7
```

Next: `forja stage autograd-from-scratch 8`
