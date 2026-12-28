# Stage 8: Walk back

**Edit:** `value.py` → `backward`

## Context

Now everything comes together. If x moves y by 2, and y moves the end by 5, then x moves the end by 10. Slopes along a way are multiplied, and different ways are added.

## Your task

Set grad to 0 for all nodes in order(end), and to 1 for `end`. Then go from the end to the beginning. Each node adds slope * its own grad to the grad of each input.

## Not in this stage

- In PyTorch the grads of two walks add up until you clear them. Here each walk begins with 0.

## Example

```python
>>> a = Value(3); b = a * a + a
>>> backward(b)
>>> a.grad
7.0
```

## Predict

> How many walks do you need for a million weights?

## Check

```bash
forja test autograd-from-scratch --stage 8
```

Next: `forja stage autograd-from-scratch 9`
