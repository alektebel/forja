# Stage 44: The loss in pieces

**Edit:** `wide.py` → `loss`

## Context

With log_sum, everybody can compute the probabilities of their own letters. Only one machine has the score of the right letter. The others contribute 0.

## Your task

Return the mean of log_sum - score of the right letter, as a float, and the gradient of your columns: (exp(scores - log_sum) - 1 where the right letter is) / y.size.

## Example

```python
>>> scores = np.zeros((1, 2, len(LETTERS))); y = np.array([[0, 19]])
>>> value, g = Cluster(4).run(loss, Each(np.array_split(scores, 4, -1)), y)[0]
>>> round(value, 3), g[0, 0, :2].round(3).tolist()
(3.045, [-0.476, 0.024])
```

## Predict

> How many numbers does one machine send for one token, with 200 000 letters?

## Check

```bash
forja test distributed-training-from-scratch --stage 44
```

Next: `forja stage distributed-training-from-scratch 45`
