# Stage 2: One after the other

**Edit:** `slope.py` → `slopes`

## Context

Most functions have many inputs. You move one of them and hold the others. Then the next.

## Your task

`f` takes a list of numbers. Return a list with one slope for each number in `xs`, while the others keep their value. Do not change `xs`.

## Example

```python
>>> [round(s, 4) for s in slopes(lambda p: p[0] * p[1], [2.0, 5.0])]
[5.0, 2.0]
```

## Predict

> A model has a million weights. How often do you have to run it to get all slopes like this?

## Check

```bash
forja test autograd-from-scratch --stage 2
```

Next: `forja stage autograd-from-scratch 3`
