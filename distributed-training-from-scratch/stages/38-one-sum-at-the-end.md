# Stage 38: One sum at the end

**Edit:** `wide.py` → `forward`

## Context

x @ up @ down is a sum over the neurons. If you have half of the neurons, you get half of the sum. So all parts work alone, and add up once.

## Your task

layer.part(w, x) computes the layer without `x +`, and returns the output and what it saved. Add the parts of all machines, and add x. Return that, and what your own part saved.

## Example

```python
>>> layers, params = small(); x = np.ones((1, 3, 8))
>>> parts = Each([cut(params[2], rank, 2) for rank in range(2)])
>>> y, saved = Cluster(2).run(forward, layers[2], parts, x)[0]
>>> np.allclose(y, layers[2].forward(params[2], x)[0])
True
```

## Predict

> What happens if every machine adds x before the sum?

## Check

```bash
forja test distributed-training-from-scratch --stage 38
```

Next: `forja stage distributed-training-from-scratch 39`
