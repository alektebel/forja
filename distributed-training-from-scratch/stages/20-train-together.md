# Stage 20: Train together

**Edit:** `copies.py` → `train_step`

## Context

Now four machines train one model. PyTorch calls it DistributedDataParallel. After this stage, start `python3 real.py`: your functions then run in four real processes.

## Your task

Compute the gradients with your rows, average them, and let adam.step(flat weights, flat gradient, lr) give the new flat weights. Return the mean loss of all machines as a float, and the new params.

## Example

```python
>>> layers, params = small(); x, y = examples(8, 6)
>>> adam = Adam(flatten(params).size)
>>> ends = Cluster(4).run(train_step, layers, params, adam, Each(np.split(x, 4)), Each(np.split(y, 4)), 0.01)
>>> len({loss for loss, _ in ends}), np.array_equal(flatten(ends[0][1]), flatten(ends[3][1]))
(1, True)
```

## Predict

> Everybody computes the same Adam step. What is wasted here?

## Check

```bash
forja test distributed-training-from-scratch --stage 20
```

Next: `forja stage distributed-training-from-scratch 21`
