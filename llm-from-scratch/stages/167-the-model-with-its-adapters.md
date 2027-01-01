# Stage 167: The model with its adapters

**Edit:** `lora.py` → `lora_forward`

## Context

The model now uses W + scale * A @ B wherever there is an adapter. The base weights stay as they were: each call builds the sum anew, so gradients reach A and B.

## Your task

Return forward() of params in which, in each block, every adapted w[name] is replaced by w[name] + (a @ b) * scale. Do not change params.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> np.allclose(lora_forward(p, adapters(p, ["up"], 2), cfg, np.array([[1, 2]]), 1.0).data, forward(p, cfg, np.array([[1, 2]])).data)
True
```

## Predict

> Before any training, how far is lora_forward from forward?

## Check

```bash
forja test llm-from-scratch --stage 167
```

Next: `forja stage llm-from-scratch 168`
