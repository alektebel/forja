# Stage 35: Measure surprise

**Edit:** `train.py` → `cross_entropy`

## Context

To improve, the model needs one number that says how wrong it is: how surprised it was by the right token. Minus the log of a probability does that: 0 when certain, large when it said 'impossible'.

## Your task

log_softmax(logits) gives the log-probability of every token. For text b, position t, take only the right token's: the one at [b, t, targets[b, t]]. Return minus their mean, as a Tensor. This number is the loss.

## Example

```python
>>> cross_entropy(Tensor(np.zeros((1, 1, 2))), np.array([[0]])).data
array(0.69314718)
```

## Predict

> A new model knows nothing and has 320 tokens to choose from. What is its loss, roughly?

## Check

```bash
forja test llm-from-scratch --stage 35
```

Next: `forja stage llm-from-scratch 36`
