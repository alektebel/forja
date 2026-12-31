# Stage 50: The line at work

**Edit:** `line.py` → `gradients`

## Context

Now follow the plan. The network brings each batch to the right place, because everybody has the same plan.

## Your task

Cut the rows into `parts` with slices. For feed i, keep what it returns. For back i, the last machine calls cross_entropy with the output and the rows of y. Add up the gradients, and the loss, each times its share of the rows. Return the loss and your gradients.

## Example

```python
>>> layers, params = small(); x, y = examples(4, 6)
>>> mine = lambda things: Each([things[:3], things[3:]])
>>> ends = Cluster(2).run(gradients, mine(layers), mine(params), x, y, 2)
>>> np.allclose(flatten(ends[0][1] + ends[1][1]), flatten(Cluster(1).run(one.gradients, layers, params, x, y)[0][1]))
True
```

## Predict

> The layers of one machine take twice as long as the others. How fast is the line?

## Check

```bash
forja test distributed-training-from-scratch --stage 50
```

Next: `forja stage distributed-training-from-scratch 51`
