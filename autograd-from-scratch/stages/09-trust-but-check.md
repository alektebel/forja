# Stage 9: Trust, but check

**Edit:** `value.py` → `largest_gap`

## Context

A wrong slope does not crash. The network just learns badly, and you look for weeks. But you have a second way to get slopes, and it is hard to get wrong.

## Your task

`f` takes a list of Values and returns a Value. Get its slopes at `xs` with backward and with slopes(). Return the largest difference between two that belong together, without its sign.

## Example

```python
>>> largest_gap(lambda v: v[0] * v[1].tanh(), [2.0, 0.5]) < 1e-8
True
```

## Predict

> If trying is so safe, why do we not always use it?

## Check

```bash
forja test autograd-from-scratch --stage 9
```

Next: `forja stage autograd-from-scratch 10`
