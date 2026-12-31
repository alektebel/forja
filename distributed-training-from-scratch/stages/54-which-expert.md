# Stage 54: Which expert?

**Edit:** `experts.py` → `route`

## Context

A layer can have many experts, and each token visits only one. So the model has more weights, but not more work. A router gives each token a score for each expert.

## Your task

scores is (tokens, experts). Go through the tokens in order. Each one takes its best expert, if fewer than `limit` tokens have taken it already. Otherwise it gets -1. Return an array with a number for each token.

## Not in this stage

- Real routers often send a token to more than one expert, and mix the answers.

## Example

```python
>>> route(np.array([[9, 1], [8, 2], [7, 3], [1, 5]]), 2)
array([ 0,  0, -1,  1])
```

## Predict

> A token with -1 is not lost. Where does it still go?

## Check

```bash
forja test distributed-training-from-scratch --stage 54
```

Next: `forja stage distributed-training-from-scratch 55`
