# Stage 13: Learn once

**Edit:** `net.py` → `step`

## Context

Every weight now knows its slope: if I grow, the error grows by so much. So it moves the other way. That is all learning is here.

## Your task

Get the error, and walk back from it. Then change the data of each weight: subtract rate * its grad. Return the error from before, as a plain number. After this stage, `python3 run.py` draws what the network has learned.

## Example

```python
>>> net = [[[Value(1), Value(0)]]]
>>> step(net, [([1.0], 1.0)], 0.1) > step(net, [([1.0], 1.0)], 0.1)
True
```

## Predict

> What happens if the rate is very large?

## Check

```bash
forja test autograd-from-scratch --stage 13
```

Next: `forja stage autograd-from-scratch 14`
