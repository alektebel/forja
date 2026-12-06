# Stage 38: Gradients around the argmin

**Edit:** `vq.py` → `vq_gradients`

## Context

argmin has no gradient. VQ-VAE copies the decoder's gradient straight through to the encoder, moves the code toward the encoder output, and adds a commitment term so the encoder stays near its code.

## Your task

In vq.py, write vq_gradients(z, q, grad_out, beta): encoder = grad_out + 2*beta*(z - q); code = 2*(q - z).

## Example edit

```python
enc = [g + 2 * beta * (a - b) for g, a, b in zip(grad_out, z, q)]
code = [2 * (b - a) for a, b in zip(z, q)]
```

## Predict

> If z is exactly its code, what gradient reaches the encoder?

## Check

```bash
forja test video-world-model-from-scratch --stage 38
```

Next: `forja stage video-world-model-from-scratch 39`
