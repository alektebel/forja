# Stage 121: Mix them

**Edit:** `experts.py` → `mixture`

## Context

Each token's output is the sum of the experts' outputs, each times its gate. A gate of 0 adds nothing.

## Your task

Return the sum over e of expert(x, w, e) * g[..., e:e + 1]. g is (B, T, E).

## Example

```python
>>> w = weights(Config(vocab=11, width=8, heads=2, layers=1), 2)["blocks"][0]
>>> x = Tensor(np.ones((1, 1, 8)))
>>> np.allclose(mixture(x, w, Tensor([[[1.0, 0.0]]])).data, expert(x, w, 0).data)
True
```

## Predict

> This runs every expert on every token. What would real MoE do, and why is it faster?

## Check

```bash
forja test llm-from-scratch --stage 121
```

Next: `forja stage llm-from-scratch 122`
