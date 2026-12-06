# Stage 21: Six adaLN vectors from the condition

**Edit:** `dit.py` → `adaln_params`

## Context

One linear layer maps the condition (timestep plus action) to six vectors: shift, scale and gate for attention, and the same for the MLP.

## Your task

In dit.py, write adaln_params(): matvec(weight, cond) cut into six equal slices. Raise ValueError if it does not divide by six.

## Example edit

```python
out = matvec(weight, cond)
d = len(out) // 6
return tuple(out[k * d:(k + 1) * d] for k in range(6))
```

## Predict

> Which of the six multiplies the residual branch?

## Check

```bash
forja test video-world-model-from-scratch --stage 21
```

Next: `forja stage video-world-model-from-scratch 22`
