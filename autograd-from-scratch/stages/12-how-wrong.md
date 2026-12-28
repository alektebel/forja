# Stage 12: How wrong?

**Edit:** `net.py` → `error`

## Context

To learn, the network needs one number that says how bad it is. Then every weight can ask: does it get better if I grow?

## Your task

`points` is a list of (xs, wanted). The network gives one answer for each xs. Return the average of (answer - wanted) ** 2, as a Value.

## Example

```python
>>> net = [[[Value(1), Value(0)]]]
>>> error(net, [([0.0], 1.0), ([0.0], 3.0)])       # it answers 0 to both
Value(5)
```

## Predict

> Why square the difference, and not just add the differences up?

## Check

```bash
forja test autograd-from-scratch --stage 12
```

Next: `forja stage autograd-from-scratch 13`
