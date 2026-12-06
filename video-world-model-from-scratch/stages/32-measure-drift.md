# Stage 32: Measure drift

**Edit:** `forcing.py` → `drift`

## Context

The provided toy model is nearly right on one step. Fed its own output, its error compounds. Plotting this curve is how GameNGen and Oasis judge stability.

## Your task

In forcing.py, write drift(): mse(generated[i], real[i]) per step.

## Example edit

```python
return [mse(g, r) for g, r in zip(generated, real)]
```

## Predict

> Is drift at step 0 always zero?

## Check

```bash
forja test video-world-model-from-scratch --stage 32
```

Next: `forja stage video-world-model-from-scratch 33`
