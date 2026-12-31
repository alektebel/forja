# Stage 21: Who has more counts more

**Edit:** `copies.py` → `weigh`

## Context

The mean of means is right only if all have the same number of tokens. Often they do not: one has 5 rows, another one 4. This mistake is in many real programs, and nothing crashes.

## Your task

My grads are the mean over my own `tokens`. Return the mean over the tokens of all machines. You can multiply your grads by the right number, and then call average. Do not change grads.

## Example

```python
>>> grads = [[{"w": np.array([10.0])}], [{"w": np.array([0.0])}]]
>>> Cluster(2).run(weigh, Each(grads), Each([1, 9]))[0]
[{'w': array([1.])}]
```

## Predict

> What would average alone say in this example?

## Check

```bash
forja test distributed-training-from-scratch --stage 21
```

Next: `forja stage distributed-training-from-scratch 22`
