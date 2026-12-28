# Stage 3: A sum that remembers

**Edit:** `value.py` → `Value.__add__`

## Context

Trying takes two runs for each weight. There is a way that needs one run and one walk back. For that, each number has to remember what it was made of.

## Your task

Return a Value with the sum. Its inputs are two pairs: (self, slope) and (other, slope). If one of them grows by a little, how much does the sum grow? `other` may be a plain number, so use value(other).

## Example

```python
>>> a, b = Value(2), Value(5)
>>> a + b
Value(7)
>>> (a + b).inputs
((Value(2), 1.0), (Value(5), 1.0))
```

## Predict

> What is the slope of a + a for a?

## Check

```bash
forja test autograd-from-scratch --stage 3
```

Next: `forja stage autograd-from-scratch 4`
