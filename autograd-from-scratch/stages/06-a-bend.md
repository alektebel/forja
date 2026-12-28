# Stage 6: A bend

**Edit:** `value.py` → `Value.tanh`

## Context

If a network had only sums and products with weights, ten layers could do no more than one. It needs something between them that is not a straight line.

## Your task

Return tanh of the number as a Value. The slope is 1 - result * result. The function tanh from math is imported.

## Example

```python
>>> Value(0).tanh().inputs
((Value(0), 1.0),)
>>> round(Value(2).tanh().data, 4)
0.964
```

## Predict

> What is the slope at 10? What does it mean for a weight that comes before it?

## Check

```bash
forja test autograd-from-scratch --stage 6
```

Next: `forja stage autograd-from-scratch 7`
