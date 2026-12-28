# Autograd From Scratch

Your own engine for slopes: numbers that remember how they were made, one walk back for all of them, the same for whole arrays, and at the end a small GPT that learns to sort.

**32 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke autograd-from-scratch
```

## Your first stage

A network has many weights, and learning means: move each one a little in the right direction. Which direction is right? The slope tells you. The simplest way to find it is to try.

Return how steep `f` is at `x`: the difference between f(x + step) and f(x - step), divided by the distance between the two places.

```python
>>> round(slope(lambda x: x * x, 3), 4)
6.0
```

Predict: The slope of the error for one weight is 6. Should the weight grow or shrink?

```bash
forja guide autograd-from-scratch 1
forja test autograd-from-scratch --stage 1
```
