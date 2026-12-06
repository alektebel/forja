# Stage 23: A DiT block that starts as the identity

**Edit:** `dit.py` → `dit_block`

## Context

A DiT block: modulated attention, then a modulated MLP, each added back through a gate. With the adaLN weights at zero every gate is zero and the block is the identity, which is what lets a deep stack start training (adaLN-Zero).

## Your task

In dit.py, write dit_block(): h = modulate(x, sh1, sc1); x += g1 * attention(h, h, h, mask); h = modulate(x, sh2, sc2); x += g2 * (mlp_weight @ h).

## Example edit

```python
sh1, sc1, g1, sh2, sc2, g2 = adaln_params(cond, ada_weight)
```

## Predict

> With zero adaLN weights, what does the block return?

## Check

```bash
forja test video-world-model-from-scratch --stage 23
```

Next: `forja stage video-world-model-from-scratch 24`
