# Video World Model From Scratch

A world model is a video generator you can steer: it takes the frames so far
and the player's action, and produces the next frame. Oasis (Minecraft),
GameNGen (DOOM) and Genie are built this way, on the same parts as the open
video diffusion models (Wan, SkyReels). This course builds each part as one
small function, in plain Python, on a provided 4x4 game with one sprite.
Small enough to run in the phone app; exact enough that every check names
the mistake it caught.

```
python3 check.py          # stop at the first stage still to write
python3 check.py --all    # every stage
python3 check.py 22       # one stage
```

## The ten mechanisms

| File | Mechanism | Thing people get wrong |
|---|---|---|
| `vae.py` | Compress frames to latents (VAE, latent diffusion) | exp(logvar) used as the std; latents fed to diffusion unscaled |
| `flow.py` | Flow matching / rectified flow | which end is t = 0; predicting data instead of velocity; even steps where a shift helps |
| `patch.py` | Latents to tokens | scrambling pixel or channel order; dropping positions |
| `rope.py` | 3D RoPE over (t, row, col) | one rotation for all axes; the relative-position property never checked |
| `dit.py` | DiT block with adaLN-Zero | `scale` instead of `1 + scale`; gates that do not start at zero |
| `masks.py` | Spatial, temporal, block-causal attention | masks built from list order; a future frame leaking into training |
| `forcing.py` | Diffusion forcing, scheduled sampling, drift | one noise level per clip; never letting the model see its own mistakes |
| `conditioning.py` | Actions and anchor frames | concatenating instead of adding; never checking the model listens |
| `vq.py` | Discrete tokens and next-token prediction | no gradient through argmin; no commitment term |
| `latent_action.py` | Latent actions from unlabeled video | naming codes before measuring them; blocked moves |

Provided, not exercises: `tensor.py` (list-of-floats helpers) and `world.py`
(the game, plus `toy_model`, an imperfect next-frame predictor whose error
compounds, and `deaf_model`, one that ignores its controls).

## The 44 stages

| # | File | Stage |
|---|---|---|
| 1 | `vae.py` | Sample a latent you can backpropagate through (`reparameterize`) |
| 2 | `vae.py` | Price a latent: KL to a standard normal (`kl_standard_normal`) |
| 3 | `vae.py` | The VAE loss (`elbo_loss`) |
| 4 | `vae.py` | Scale latents to unit variance (`scale_factor`) |
| 5 | `flow.py` | The straight line from noise to data (`interpolate`) |
| 6 | `flow.py` | The velocity the network learns (`velocity_target`) |
| 7 | `flow.py` | The flow-matching loss (`fm_loss`) |
| 8 | `flow.py` | A sampling schedule with a shift (`timesteps`) |
| 9 | `flow.py` | Integrate from noise to data (`euler_sample`) |
| 10 | `flow.py` | Measure how curved a flow is (`one_step_error`) |
| 11 | `patch.py` | Cut a latent frame into patch tokens (`patchify`) |
| 12 | `patch.py` | Put the frame back together (`unpatchify`) |
| 13 | `patch.py` | Tokens with (t, row, col) positions (`video_tokens`) |
| 14 | `rope.py` | RoPE frequencies (`rope_angles`) |
| 15 | `rope.py` | Rotate pairs of dimensions (`rotate`) |
| 16 | `rope.py` | 3D RoPE: one slice per axis (`rope_3d`) |
| 17 | `rope.py` | Attention sees relative position only (`score`) |
| 18 | `dit.py` | A sinusoidal timestep embedding (`timestep_embedding`) |
| 19 | `dit.py` | LayerNorm without an affine (`layer_norm`) |
| 20 | `dit.py` | Shift and scale after the norm (`modulate`) |
| 21 | `dit.py` | Six adaLN vectors from the condition (`adaln_params`) |
| 22 | `dit.py` | Masked scaled dot-product attention (`attention`) |
| 23 | `dit.py` | A DiT block that starts as the identity (`dit_block`) |
| 24 | `masks.py` | Spatial attention: same frame (`spatial_mask`) |
| 25 | `masks.py` | Temporal attention: same place (`temporal_mask`) |
| 26 | `masks.py` | Block-causal attention (`block_causal_mask`) |
| 27 | `masks.py` | Audit a mask for future leaks (`leaks`) |
| 28 | `forcing.py` | A noise level per frame (`independent_levels`) |
| 29 | `forcing.py` | Noise each frame at its own level (`noisy_sequence`) |
| 30 | `forcing.py` | Scheduled sampling (`scheduled_inputs`) |
| 31 | `forcing.py` | Generate frame by frame (`rollout`) |
| 32 | `forcing.py` | Measure drift (`drift`) |
| 33 | `conditioning.py` | Add the action to the condition (`condition`) |
| 34 | `conditioning.py` | Pin anchor frames (`apply_anchors`) |
| 35 | `conditioning.py` | Check that the controls matter (`action_sensitivity`) |
| 36 | `vq.py` | The nearest code (`nearest`) |
| 37 | `vq.py` | Quantize a batch (`quantize`) |
| 38 | `vq.py` | Gradients around the argmin (`vq_gradients`) |
| 39 | `vq.py` | Count which token follows which (`bigram_counts`) |
| 40 | `vq.py` | Predict the next token (`predict_next`) |
| 41 | `latent_action.py` | Where the sprite is (`centroid`) |
| 42 | `latent_action.py` | How it moved (`motion`) |
| 43 | `latent_action.py` | Latent actions from unlabeled frames (`infer_actions`) |
| 44 | `latent_action.py` | Name the codes after the fact (`purity`) |

## Roadmap this follows

1. VAEs and latent diffusion → `vae.py`
2. Flow matching → `flow.py`
3. Spatio-temporal attention, 3D RoPE → `rope.py`, `masks.py`
4. Diffusion Transformers, patchify, adaLN → `patch.py`, `dit.py`
5. Block-causal attention → `masks.py`
6. Diffusion forcing vs scheduled sampling → `forcing.py`
7. Anchor / goal conditioning → `conditioning.py`
8. Action conditioning → `conditioning.py`
9. Latent actions → `latent_action.py`
10. VQ-VAEs and autoregressive tokens → `vq.py`

## Where it stops

- Nothing is trained at scale. Weights are given or zero, and the "model" in
  the forcing stages is a fixed toy. The checks test each part's arithmetic
  and the properties that make it work (identity at init, relative position,
  no future leak, compounding drift), not image quality.
- No convolutions, no 3D causal VAE, no text encoder or cross-attention.
- No distillation to few steps (CausVid, Self Forcing) and no KV caching for
  real-time rollout. `one_step_error` measures what those methods buy.

## Reading

- Lilian Weng, *What are Diffusion Models?* and *Diffusion Models for Video Generation*
- Sander Dieleman, *Perspectives on diffusion*; Cambridge MLG, *An introduction to Flow Matching*
- Ha & Schmidhuber, *World Models*; Decart, *Oasis*
- Papers: VAE (1312.6114), Latent Diffusion (2112.10752), Flow Matching
  (2210.02747), Rectified Flow (2209.03003), TimeSformer (2102.05095), RoPE
  (2104.09864), DiT (2212.09748), Wan (2503.20314), Diffusion Forcing
  (2407.01392), Scheduled Sampling (1506.03099), Self Forcing (2506.08009),
  GameNGen (2408.14837), DIAMOND (2405.12399), VQ-VAE (1711.00937), Genie
  (2402.15391), CausVid (2412.07772)
