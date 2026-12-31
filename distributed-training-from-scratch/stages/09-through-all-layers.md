# Stage 9: Through all layers

**Edit:** `one.py` → `forward`

## Context

Before you share the work, you need the right answer from one machine. The model is a list of layers. Each one takes the output of the last, and saves what it needs for the way back.

## Your task

Give x to the first layer, its output to the next, and so on. Return the last output, and a list with what each layer saved. Call layer.forward(w, x) with `await me.do(layer.forward, w, x)`. So the machine spends time on it.

## Not in this stage

- What a layer computes is in model.py, and in llm-from-scratch.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> scores, saved = Cluster(1).run(forward, layers, params, x)[0]
>>> scores.shape, len(saved) == len(layers)
((2, 5, 21), True)
```

## Predict

> Which needs more memory in training: the weights, or what is saved?

## Check

```bash
forja test distributed-training-from-scratch --stage 9
```

Next: `forja stage distributed-training-from-scratch 10`
