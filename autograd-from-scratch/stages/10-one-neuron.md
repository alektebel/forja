# Stage 10: One neuron

**Edit:** `net.py` → `neuron`

## Context

A neuron is a small calculation. It weighs its inputs, adds them, and bends the sum. The weights are what it learns.

## Your task

Multiply each x by its weight and add everything. There is one weight more than there are inputs: add the last one as it is. Return tanh of the sum.

## Example

```python
>>> neuron([Value(2), Value(-1), Value(0.5)], [1.0, 2.0])      # tanh(2 - 2 + 0.5)
Value(0.462117)
```

## Predict

> All inputs are 0. What does the neuron answer, with and without the last weight?

## Check

```bash
forja test autograd-from-scratch --stage 10
```

Next: `forja stage autograd-from-scratch 11`
