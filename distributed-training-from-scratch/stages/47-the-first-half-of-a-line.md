# Stage 47: The first half of a line

**Edit:** `line.py` → `feed`

## Context

There is a third way to cut a model: the first machine takes the first layers, the next one goes on. Only the output between two layers has to travel.

## Your task

Your layers and params are only your own. Machine 0 starts with x, and all others receive from the machine before them. Run your layers with forward from one.py. Send the output on, if you are not the last. Return the output, and what was saved.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> mine = lambda things: Each([things[:3], things[3:]])
>>> ends = Cluster(2).run(feed, mine(layers), mine(params), Each([x, None]))
>>> [y.shape for y, _ in ends]
[(2, 5, 8), (2, 5, 21)]
```

## Predict

> What does machine 0 do while machine 1 works?

## Check

```bash
forja test distributed-training-from-scratch --stage 47
```

Next: `forja stage distributed-training-from-scratch 48`
