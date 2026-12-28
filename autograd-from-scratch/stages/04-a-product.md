# Stage 4: A product

**Edit:** `value.py` → `Value.__mul__`

## Context

In 2 * 5, let the 2 grow by a little. The product grows by 5 times as much.

## Your task

Return a Value with the product, and with the pairs for self and other. Each slope is a plain number, not a Value.

## Example

```python
>>> (Value(2) * Value(5)).inputs
((Value(2), 5.0), (Value(5), 2.0))
```

## Predict

> If one factor is 0, what does the other one learn from this product?

## Check

```bash
forja test autograd-from-scratch --stage 4
```

Next: `forja stage autograd-from-scratch 5`
