# Stage 5: A power

**Edit:** `value.py` → `Value.__pow__`

## Context

With a power you get squares, and also division: 1 / x is x ** -1. The slope is a rule that you may know from school.

## Your task

Return self ** n as a Value. n is a plain number, so there is only one input. The slope is n * x ** (n - 1), where x is the number in self.

## Not in this stage

- 0 ** 0 is 1 in Python, but its slope asks for 0 ** -1, and that stops. Nobody needs it here.

## Example

```python
>>> (Value(3) ** 2).inputs
((Value(3), 6.0),)
>>> Value(1) / Value(4)          # uses your power and product
Value(0.25)
```

## Predict

> What is the slope of 1 / x at x = 2?

## Check

```bash
forja test autograd-from-scratch --stage 5
```

Next: `forja stage autograd-from-scratch 6`
