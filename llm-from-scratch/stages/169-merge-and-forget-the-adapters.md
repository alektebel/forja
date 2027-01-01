# Stage 169: Merge and forget the adapters

**Edit:** `lora.py` → `merged`

## Context

Kept apart, one base model can serve many tasks. Merged, the adapters cost nothing at run time: W + scale * A @ B is one matrix again.

## Your task

Return a copy of params in which each adapted matrix of each block has (a @ b) * scale added. Plain arrays: later changes to the adapters must not reach it.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> np.allclose(merged(p, adapters(p, ["up"], 2), 1.0)["blocks"][0]["up"].data, p["blocks"][0]["up"].data)
True
```

## Predict

> After merging, does forward() of the merged model give lora_forward's scores exactly?

## Check

```bash
forja test llm-from-scratch --stage 169
```

Next: `forja stage llm-from-scratch 170`
