# Stage 166: Two thin matrices

**Edit:** `lora.py` → `adapters`

## Context

Full fine-tuning moves every weight, and Adam keeps two more numbers for each. LoRA leaves the model as it is and learns, next to a matrix W, two thin ones: A (rows, r) and B (r, cols).

## Your task

Return {"blocks": [one dict per block]}. For each block and each name: "<name>.a" of shape (rows, rank) from N(0, 0.08), "<name>.b" of zeros (rank, cols); rows, cols from w[name]. One generator, default_rng(seed).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> lo = adapters(init_params(cfg), ["query"], 2)
>>> lo["blocks"][0]["query.b"].data.tolist()
[[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]
```

## Predict

> Why zeros in B and not in A too?

## Check

```bash
forja test llm-from-scratch --stage 166
```

Next: `forja stage llm-from-scratch 167`
