# Stage 33: Add the action to the condition

**Edit:** `conditioning.py` → `condition`

## Context

An action reaches every DiT block through adaLN: embed it and add it to the timestep embedding. Adding keeps the width; concatenating would change every weight shape.

## Your task

In conditioning.py, write condition(): t_emb + table[action]. Raise KeyError for an unknown action.

## Example edit

```python
if action not in table:
    raise KeyError(action)
return add(t_emb, table[action])
```

## Predict

> Why add rather than concatenate?

## Check

```bash
forja test video-world-model-from-scratch --stage 33
```

Next: `forja stage video-world-model-from-scratch 34`
