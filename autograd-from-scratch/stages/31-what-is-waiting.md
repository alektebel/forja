# Stage 31: What is waiting?

**Edit:** `layers.py` → `memory`

## Context

Until the walk back, every result has to stay in memory. For a large model this is often more than the weights, and it decides what fits on a GPU.

## Your task

Return how many numbers all results in order(end) hold together. A result is a node with inputs. Data and weights have none, and do not count.

## Not in this stage

- Some results are not really needed for the way back, those of a sum for example. A real engine throws them away.

## Example

```python
>>> x = Tensor(np.ones((2, 3)))
>>> memory((x * 2).sum())           # 6 numbers and 1
7
```

## Predict

> Your model gets twice as many rows at once. What happens to this number, and what to the weights?

## Check

```bash
forja test autograd-from-scratch --stage 31
```

Next: `forja stage autograd-from-scratch 32`
