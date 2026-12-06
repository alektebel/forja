# Stage 26: Block-causal attention

**Edit:** `masks.py` → `block_causal_mask`

## Context

A world model generates frame by frame. Inside the current frame, tokens attend both ways; across frames, only to the past. That is block-causal attention, the frame-level version of a language model's causal mask.

## Your task

In masks.py, write block_causal_mask(): True when the key's frame is not after the query's frame. Use positions, not list order.

## Example edit

```python
return [[q[0] <= p[0] for q in positions] for p in positions]
```

## Predict

> Does a token in frame 1 see a token in frame 1 that comes later in the list?

## Check

```bash
forja test video-world-model-from-scratch --stage 26
```

Next: `forja stage video-world-model-from-scratch 27`
